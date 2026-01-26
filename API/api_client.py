import logging
from typing import List, Dict, Any, Optional

import httpx
from fastapi import HTTPException

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
api_client_logger = logging.getLogger(__name__)


class APIClient:
    def __init__(self) -> None:
        self.base_url: str = 'https://api.open-meteo.com/v1'
        self.client: httpx.AsyncClient = httpx.AsyncClient(timeout=30.0)

    async def __aenter__(self) -> "APIClient":
        return self

    async def __aexit__(self, exc_type: Optional[type[BaseException]], exc_val: Optional[BaseException],
                        exc_tb: Optional[Any]) -> None:
        await self.close()

    async def close(self) -> None:
        await self.client.aclose()

    async def get_weather_by_coordinates(self, latitude: float, longitude: float) -> Dict[str, Any]:
        try:
            api_client_logger.info('Request to get weather by coordinates')
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": ["temperature_2m", "wind_speed_10m", "relative_humidity_2m", "precipitation",
                            "surface_pressure"],
                "timezone": "auto"
            }
            response = await self.client.get(url=f"{self.base_url}/forecast", params=params)
            response.raise_for_status()
            result = response.json()['current']
            weather_data = {
                'temperature': result['temperature_2m'],
                'humidity': result['relative_humidity_2m'],
                'wind_speed': result['wind_speed_10m'],
                'precipitation': result['precipitation'],
                'pressure': result['surface_pressure']
            }
            api_client_logger.info('Weather received')
            return weather_data

        except httpx.HTTPStatusError as e:
            api_client_logger.error('Error getting weather', exc_info=True)
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)

        except Exception as e:
            api_client_logger.error('Error getting weather', exc_info=True)
            raise

    async def get_city_coordinates(self, city_name: str) -> Dict[str, Any]:
        try:
            api_client_logger.info(f'Request to get coordinates for city: {city_name}')
            geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
            params = {
                "name": city_name,
                "count": 1,
                "language": "en",
                "format": "json"
            }
            response = await self.client.get(url=geocoding_url, params=params)
            response.raise_for_status()
            result = response.json()

            if not result.get('results') or len(result['results']) == 0:
                raise HTTPException(
                    status_code=404,
                    detail=f'City "{city_name}" not found'
                )

            city_data = result['results'][0]
            api_client_logger.info(f'Coordinates found: {city_data["latitude"]}, {city_data["longitude"]}')
            return {
                'latitude': city_data['latitude'],
                'longitude': city_data['longitude'],
                'name': city_data['name'],
                'country': city_data.get('country', '')
            }

        except httpx.HTTPStatusError as e:
            api_client_logger.error('Error getting city coordinates', exc_info=True)
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)

        except Exception as e:
            api_client_logger.error('Error getting city coordinates', exc_info=True)
            raise

    async def get_weather_by_city_and_time(
            self,
            city_name: str,
            target_time: str,
            parameters: List[str]
    ) -> Dict[str, Any]:
        try:
            api_client_logger.info(f'Request to get weather for {city_name} at {target_time}')

            city_coords = await self.get_city_coordinates(city_name)
            latitude = city_coords['latitude']
            longitude = city_coords['longitude']

            hourly_params = []
            if 'temperature' in parameters:
                hourly_params.append('temperature_2m')
            if 'humidity' in parameters:
                hourly_params.append('relative_humidity_2m')
            if 'wind_speed' in parameters:
                hourly_params.append('wind_speed_10m')
            if 'precipitation' in parameters:
                hourly_params.append('precipitation')

            if not hourly_params:
                raise HTTPException(
                    status_code=400,
                    detail='At least one weather parameter must be selected'
                )

            normalized_time = target_time.replace(' ', 'T')
            if 'T' in normalized_time:
                date_part, time_part = normalized_time.split('T')
                if ':' in time_part:
                    hour = time_part.split(':')[0]
                    normalized_time = f"{date_part}T{hour.zfill(2)}:00"
                else:
                    normalized_time = f"{date_part}T00:00"
            else:
                normalized_time = f"{normalized_time}T00:00"

            date_only = normalized_time.split('T')[0]

            params = {
                "latitude": latitude,
                "longitude": longitude,
                "hourly": hourly_params,
                "timezone": "auto",
                "start_date": date_only,
                "end_date": date_only
            }

            response = await self.client.get(url=f"{self.base_url}/forecast", params=params)
            response.raise_for_status()
            result = response.json()

            hourly_data = result.get('hourly', {})
            times = hourly_data.get('time', [])

            target_time_index = None
            for i, time_str in enumerate(times):
                if time_str == normalized_time or time_str.startswith(normalized_time):
                    target_time_index = i
                    break

            if target_time_index is None:
                raise HTTPException(
                    status_code=404,
                    detail=f'Weather data not found for time {target_time}. Available times for {date_only}'
                )

            weather_data = {
                'city': city_name,
                'time': times[target_time_index],
                'latitude': latitude,
                'longitude': longitude
            }

            if 'temperature' in parameters:
                weather_data['temperature'] = hourly_data.get('temperature_2m', [])[target_time_index]
            if 'humidity' in parameters:
                weather_data['humidity'] = hourly_data.get('relative_humidity_2m', [])[target_time_index]
            if 'wind_speed' in parameters:
                weather_data['wind_speed'] = hourly_data.get('wind_speed_10m', [])[target_time_index]
            if 'precipitation' in parameters:
                weather_data['precipitation'] = hourly_data.get('precipitation', [])[target_time_index]

            api_client_logger.info('Weather data received')
            return weather_data

        except HTTPException:
            raise
        except httpx.HTTPStatusError as e:
            api_client_logger.error('Error getting weather by city and time', exc_info=True)
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)

        except Exception as e:
            api_client_logger.error('Error getting weather by city and time', exc_info=True)
            raise HTTPException(status_code=500, detail=str(e))
