import datetime
from typing import Optional, Type, Dict
import logging

from sqlalchemy.orm import Session

from DataBase.models import City

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

city_repo_logger = logging.getLogger(__name__)




class CityRepo:
    def __init__(self, db: Session):
        self.db = db

    def add_city(self, name: str, latitude: float, longitude: float) -> City:
        try:
            city = City(name=name, latitude=latitude, longitude=longitude)
            self.db.add(city)
            self.db.commit()
            self.db.refresh(city)
            city_repo_logger.info(f'Successful add city [{repr(city)}] in the database')
            return city
        except Exception:
            city_repo_logger.error(f'Error when adding a new city in the database', exc_info=True)

    def get_all_cites(self) -> list[Type[City]] | None:
        try:
            cites = self.db.query(City).all()
            city_repo_logger.info('Successfully retrieving list of all cites from the database')
            return cites
        except Exception:
            city_repo_logger.error(f'Error when getting all cites from DataBase', exc_info=True)

    def get_city_by_id(self, id: int) -> Optional[City] | None:
        try:
            city = self.db.query(City).filter(City.id == id).first()
            city_repo_logger.info(f'Successfully retrieving the user [{repr(city)}] from the database')
            return city
        except Exception:
            city_repo_logger.error(f'Error when getting user [{id}] from DataBase', exc_info=True)

    def update_city_weather(self, id: int, last_update: datetime.datetime, weather_data: Dict[str, float]) -> Type[City] | None:
        city = self.get_city_by_id(id)

        city.last_update = last_update
        try:
            if city.weather:
                weather = city.weather
                weather.temperature = float(weather_data['temperature'])
                weather.humidity = float(weather_data['humidity'])
                weather.wind_speed = float(weather_data['wind_speed'])
                weather.precipitation = float(weather_data['precipitation'])
                weather.pressure = float(weather_data['pressure'])
            city_repo_logger.info(f'Successfully update city [{repr(city)}] weather in DataBase')
            self.db.commit()
            self.db.refresh(city)
            return city
        except Exception:
            city_repo_logger.error(f'Error when updating city [{repr(city)}] in DataBase')

    def delete_city(self, id: int) -> Type[City] | None:
        city = self.get_city_by_id(id)
        try:
            if city:
                self.db.delete(city)
                self.db.commit()
                city_repo_logger.info(f'Successfully delete city [{repr(city)}] from DataBase')
            return city
        except Exception:
            city_repo_logger.error(f'Error when deleting city [{repr(city)}] from Database')