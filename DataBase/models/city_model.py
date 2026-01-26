import datetime
import logging

from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import relationship

from DataBase.core.db_connection import Base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

city_model_logger = logging.getLogger(__name__)

class City(Base):
    __tablename__ = 'cities'

    id = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    name = Column(String, unique=False, nullable=False)
    latitude = Column(Float, unique=False, nullable=False)
    longitude = Column(Float, unique=False, nullable=False)
    last_update = Column(DateTime, unique=False, nullable=False, default=datetime.datetime.now)
    create_time = Column(DateTime, unique=False, nullable=False, default=datetime.datetime.now)

    weather = relationship(
        argument="Weather",
        back_populates="city",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        try:
            return f'Cities(id={self.id}, name={self.name}, latitude={self.latitude}, longitude={self.longitude}, last_update={self.last_update}, create_time={self.create_time})'
        except Exception:
            city_model_logger.error('Error from returning of string format Cities model', exc_info=True)
