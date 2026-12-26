# INFOTECS_2026

Тестовое задание стажировки INFOTECS 2026 «Python Разработчик»: REST-сервис
погоды на FastAPI, который хранит города в SQLite и берёт текущую погоду и
почасовой прогноз из [Open-Meteo](https://open-meteo.com/).

## Возможности

- текущая погода по координатам: температура, влажность, ветер, осадки и
  давление;
- добавление города в локальную базу и сразу её заполнение погодой;
- список сохранённых городов с последней погодой;
- погода в произвольном городе на выбранный час по данным Open-Meteo;
- фоновое обновление погоды для сохранённых городов;
- healthcheck и автоматическая документация Swagger/OpenAPI.

## Стек

- Python, FastAPI, Uvicorn
- SQLAlchemy 2 + SQLite (`data/DB.db`)
- httpx для запросов к Open-Meteo (без API-ключа)
- pytest + pytest-mock для тестов

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python script.py
```

Приложение поднимается на `http://127.0.0.1:8000`:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

При старте приложение создаёт таблицы в `data/DB.db` (файл появляется
автоматически) и запускает фоновый `weather_updater`. Каждые 60 секунд он
проверяет сохранённые города и обновляет погоду тем, у кого `last_update`
старше 15 минут. При добавлении города погода запрашивается сразу.

## API

Все маршруты имеют префикс `/weather`.

### 1. Погода по координатам

**GET** `/weather/weather-by-coordinates`

Параметры: `latitude` (float), `longitude` (float).

```bash
curl "http://127.0.0.1:8000/weather/weather-by-coordinates?latitude=55.7558&longitude=37.6173"
```

### 2. Добавить город

**POST** `/weather/add-city`

Параметры: `name` (string), `latitude` (float), `longitude` (float).

```bash
curl -X POST "http://127.0.0.1:8000/weather/add-city?name=Moscow&latitude=55.7558&longitude=37.6173"
```

### 3. Города с погодой

**GET** `/weather/all-cities`

```bash
curl "http://127.0.0.1:8000/weather/all-cities"
```

### 4. Погода по городу и времени

**GET** `/weather/weather-by-city-name-and-time`

Параметры: `city_name` (string), `time` (string, `YYYY-MM-DD HH:MM` или
`YYYY-MM-DD`), `parameters` (повторяемый список: `temperature`, `humidity`,
`wind_speed`, `precipitation`; по умолчанию все четыре). Координаты города
определяются через geocoding Open-Meteo, погода берётся из почасового
прогноза на указанную дату.

```bash
curl "http://127.0.0.1:8000/weather/weather-by-city-name-and-time?city_name=Moscow&time=2024-01-01%2012:00&parameters=temperature&parameters=humidity"
```

### 5. Проверка состояния

**GET** `/weather/health`

```bash
curl "http://127.0.0.1:8000/weather/health"
```

## Тесты

```bash
pip install -r tests/requirements.txt
pytest tests/
```

Тесты используют `TestClient` и моки для Open-Meteo и репозитория, поэтому
сеть и реальная база для них не нужны.

## Структура проекта

```text
INFOTECS_2026/
├── API/
│   ├── api_client.py             # клиент Open-Meteo (forecast + geocoding)
│   └── routs/
│       ├── pydantic_models.py    # Pydantic-схемы ответов
│       └── weather.py            # роутер /weather/*
├── DataBase/
│   ├── core/db_connection.py     # подключение к SQLite, create_tables
│   ├── models/                   # SQLAlchemy-модели City и Weather
│   └── repositories/city_repo.py # репозиторий городов и погоды
├── data/                         # DB.db (создаётся при запуске) и ТЗ
├── tests/test_weather_api.py     # unit-тесты API
├── script.py                     # точка входа: FastAPI + фоновый updater
├── weather_updater.py            # периодическое обновление погоды
├── requirements.txt
└── ruff.toml
```

## Техническое задание

Проект создан в рамках стажировки INFOTECS 2026. Полное ТЗ —
[Тестовое задание.pdf](data/Тестовое_задание.pdf).

## Автор

- [reneget_](https://github.com/reneget)

## Лицензия

MIT — см. [LICENSE](LICENSE).
