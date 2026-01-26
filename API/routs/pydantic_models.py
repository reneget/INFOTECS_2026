import datetime

from pydantic import BaseModel


class WeatherResponse(BaseModel):
    id: int
    temperature: float
    humidity: float
    wind_speed: float
    precipitation: float
    pressure: float


class CityWithWeatherResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    last_update: datetime.datetime
    create_time: datetime.datetime
    weather: WeatherResponse | None = None
