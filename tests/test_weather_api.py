from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from API.routs.weather import weather_router
from DataBase.core.db_connection import get_db

app = FastAPI()
app.include_router(weather_router)


@pytest.fixture
def client():
    return TestClient(app)


def test_weather_by_coordinates(mocker, client):
    mock_api_client = mocker.patch('API.routs.weather.APIClient')
    mock_api_client.return_value.get_weather_by_coordinates = AsyncMock(return_value={
        'temperature': 20.5,
        'humidity': 65.0,
        'wind_speed': 10.2,
        'precipitation': 0.0,
        'pressure': 1013.25
    })

    response = client.get(
        "/weather/weather-by-coordinates",
        params={"latitude": 55.7558, "longitude": 37.6173}
    )

    assert response.status_code == 200
    assert response.json()['temperature'] == 20.5


def test_add_city(mocker, client):
    mock_db = MagicMock()
    mock_city = MagicMock()
    mock_city.id = 1
    mock_city.name = "Moscow"
    mock_city.__repr__ = lambda self: f"City(id={self.id}, name={self.name})"

    mock_city_repo = mocker.patch('API.routs.weather.CityRepo')
    mock_city_repo.return_value.add_city.return_value = mock_city
    mock_city_repo.return_value.update_city_weather.return_value = mock_city

    mock_api_client = mocker.patch('API.routs.weather.APIClient')
    mock_api_client.return_value.get_weather_by_coordinates = AsyncMock(return_value={
        'temperature': 20.5,
        'humidity': 65.0,
        'wind_speed': 10.2,
        'precipitation': 0.0,
        'pressure': 1013.25
    })

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    response = client.post(
        "/weather/add-city",
        params={"name": "Moscow", "latitude": 55.7558, "longitude": 37.6173}
    )

    assert response.status_code == 200
    app.dependency_overrides.clear()


def test_all_cities(mocker, client):
    mock_db = MagicMock()
    mock_city = MagicMock()
    mock_city.id = 1
    mock_city.name = "Moscow"
    mock_city.latitude = 55.7558
    mock_city.longitude = 37.6173

    mock_city_repo = mocker.patch('API.routs.weather.CityRepo')
    mock_city_repo.return_value.get_all_cites.return_value = [mock_city]

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    response = client.get("/weather/all-cities")

    assert response.status_code == 200
    assert len(response.json()) == 1
    app.dependency_overrides.clear()


def test_weather_by_city_name_and_time(mocker, client):
    mock_api_client = mocker.patch('API.routs.weather.APIClient')
    mock_api_client.return_value.get_weather_by_city_and_time = AsyncMock(return_value={
        'city': 'Moscow',
        'temperature': 20.5,
        'humidity': 65.0
    })

    response = client.get(
        "/weather/weather-by-city-name-and-time",
        params={
            "city_name": "Moscow",
            "time": "2024-01-01 12:00",
            "parameters": ["temperature"]
        }
    )

    assert response.status_code == 200
    assert response.json()['city'] == 'Moscow'


def test_healthcheck(client):
    response = client.get("/weather/health")
    assert response.status_code == 200
