import asyncio
import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

import API
from DataBase.core.db_connection import create_tables
from weather_updater import weather_updater

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info('Creating Tables')
    create_tables()
    logger.info('Tables created')
    
    logger.info('Starting weather updater task')
    task = asyncio.create_task(weather_updater())
    logger.info('Weather updater task started')
    
    yield

    logger.info('Shutting down weather updater task')
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        logger.info('Weather updater task cancelled')


app = FastAPI(lifespan=lifespan)
logger.info('FastAPI object initialized')

logger.info('Connecting routers')
app.include_router(API.weather_router)
logger.info('Routers are connected')


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
