import httpx
from typing import List, Dict, Any, Optional
from fastapi import HTTPException
import logging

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
    
    async def __aexit__(self, exc_type: Optional[type[BaseException]], exc_val: Optional[BaseException], exc_tb: Optional[Any]) -> None:
        await self.close()
    
    async def close(self) -> None:
        await self.client.aclose()
    
    # User methods
    async def get_weather_by_coordinates(self, latitude: float, longitude: float) -> Dict[str, Any]:
        try:
            api_client_logger.info('Request to get weather by coordinates')
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": ["temperature_2m", "wind_speed_10m", "relative_humidity_2m", "precipitation", "surface_pressure"],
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
                'surface': result['surface_pressure']
            }
            api_client_logger.info('Weather received')
            return weather_data

        except httpx.HTTPStatusError as e:
            api_client_logger.error('Error getting weather', exc_info=True)
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)

        except Exception as e:
            api_client_logger.error('Error getting weather', exc_info=True)
            raise