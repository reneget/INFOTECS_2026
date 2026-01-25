import logging
import datetime
from fastapi import APIRouter, status, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from DataBase.core.db_connection import get_db
from DataBase.repositories import CityRepo

from ..api_client import APIClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

weather_logger = logging.getLogger(__name__)

weather_router = APIRouter(
    prefix='/weather',
    tags=['weather']
)


@weather_router.get('/weather-by-coordinates')
async def weather_by_coordinates_api(latitude: float = Query(...), longitude: float = Query(...)):
    try:
        weather_logger.info(f'Request to get weather: coordinates={(latitude, longitude)}')
        api_client = APIClient()
        weather = await api_client.get_weather_by_coordinates(latitude=latitude, longitude=longitude)
        weather_logger.info('Weather received')
        weather_logger.debug(repr(weather))

        if weather is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Weather not found'
            )
        return weather

    except HTTPException:
        weather_logger.error('Error getting user', exc_info=True)
        raise
    except Exception as e:
        weather_logger.error('Error getting user', exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@weather_router.post('/add-city')
async def add_city_api(
        db: Session = Depends(get_db),
        name: str = Query(...),
        latitude: float = Query(...),
        longitude: float = Query(...),
):
    try:
        weather_logger.info('Request to add city')
        new_city = CityRepo(db).add_city(name=name, latitude=latitude, longitude=longitude)
        weather_logger.info('City updated')

        if new_city is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='City not found'
            )

        api_client = APIClient()
        new_weather = await api_client.get_weather_by_coordinates(new_city.latitude, new_city.longitude)
        CityRepo.update_city_weather(
            id=new_city.id,
            last_update=datetime.datetime.now(),
            weather_data=new_weather
        )

        return repr(new_city)
    except Exception as e:
        weather_logger.error('Error adding new city', exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@weather_router.get('/cities-list')
async def cities_list_api(db: Session = Depends(get_db)):
    try:
        weather_logger.info(f'Request to get weather from cities list')
        cities_list = CityRepo(db).get_all_cites()
        weather_logger.info('All cities retrieved')


        return cities_list

    except HTTPException:
        weather_logger.error('Error getting cities', exc_info=True)
        raise
    except Exception as e:
        weather_logger.error('Error getting cities', exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@weather_router.get('/health', status_code=status.HTTP_200_OK)
async def healthcheck():
    try:
        weather_logger.info('Start healthcheck')
        return {'status': 'OK'}
    except Exception as e:
        weather_logger.error('Error when healthcheck', exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
