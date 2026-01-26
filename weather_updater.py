import asyncio
import datetime
import logging

from API.api_client import APIClient
from DataBase.core.db_connection import SessionLocal
from DataBase.repositories import CityRepo

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

weather_updater_logger = logging.getLogger(__name__)


async def weather_updater():
    client = APIClient()
    try:
        while True:
            db = SessionLocal()
            try:
                cities_list = CityRepo(db).get_all_cites()
                if cities_list:
                    for city in cities_list:
                        try:
                            time_diff = datetime.datetime.now() - city.last_update
                            if time_diff >= datetime.timedelta(minutes=15):
                                weather_updater_logger.info(f'Updating weather for city: {city.name}')
                                new_weather = await client.get_weather_by_coordinates(city.latitude, city.longitude)
                                if new_weather:
                                    CityRepo(db).update_city_weather(
                                        id=city.id,
                                        last_update=datetime.datetime.now(),
                                        weather_data=new_weather
                                    )
                        except Exception as e:
                            weather_updater_logger.error(f'Error updating weather for city {city.name}', exc_info=True)
                else:
                    weather_updater_logger.debug('No cities found in database')
            except Exception as e:
                weather_updater_logger.error('Error in weather updater cycle', exc_info=True)
            finally:
                db.close()
            
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        weather_updater_logger.info('Weather updater task cancelled')
        raise
    except Exception as e:
        weather_updater_logger.error('Fatal error in weather updater', exc_info=True)
    finally:
        await client.close()
