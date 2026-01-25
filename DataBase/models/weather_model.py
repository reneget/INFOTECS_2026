import logging

from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship

from DataBase.core.db_connection import Base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

weather_model_logger = logging.getLogger(__name__)


class Weather(Base):
    __tablename__ = 'weather'

    id = Column(Integer, primary_key=True, autoincrement=True, nullable=False)  # Оставлено просто как хороший тон программирования
    temperature = Column(Float, unique=False, nullable=False)
    humidity = Column(Float, unique=False, nullable=False)
    wind_speed = Column(Float, unique=False, nullable=False)
    precipitation = Column(Float, unique=False, nullable=False)
    pressure = Column(Float, unique=False, nullable=False)

    city_id = Column(
        Integer,
        ForeignKey('cities.id', ondelete="CASCADE"),
        unique=True,
        nullable=True  # Разрешаем NULL - город может быть без погоды
    )
    city = relationship("City", back_populates="weather")

    def __repr__(self):
        try:
            return f'Weather(id={self.id}, temperature={self.temperature}, humidity={self.humidity}, wind_speed={self.wind_speed}, precipitation={self.precipitation}, pressure={self.pressure})'
        except Exception as e:
            weather_model_logger.error(f'Error from returning of string format Cities model', exc_info=True)
