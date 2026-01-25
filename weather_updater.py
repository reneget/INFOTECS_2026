import asyncio
import datetime

from sqlalchemy.orm import Session

from API.api_client import APIClient
from DataBase.core.db_connection import get_db
from DataBase.repositories import CityRepo


async def weather_updater(db: Session = get_db):
    client = APIClient()
    while True:
        cities_list = CityRepo(db).get_all_cites()
        for city in cities_list:
            if datetime.datetime.now() - city.last_update <= datetime.timedelta(minutes=15):
                new_weather = await client.get_weather_by_coordinates(city.latitude, city.longitude)
                CityRepo.update_city_weather(
                    id=city.id,
                    last_update=datetime.datetime.now(),
                    weather_data=new_weather
                )
        await asyncio.sleep(60)
