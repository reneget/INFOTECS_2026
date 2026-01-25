from fastapi import FastAPI
import uvicorn
import logging
import asyncio
from weather_updater import weather_updater

import API

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

logger.info('Creating Tables')
logger.info('Tables created')

app = FastAPI()
logger.info('FastAPI object initialized')


logger.info('Connecting routers')
app.include_router(API.weather_router)

logger.info('Routers are connected')


if __name__ == "__main__":
    # asyncio.create_task(weather_updater())
    uvicorn.run(app, host="127.0.0.1", port=8000)
