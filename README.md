# INFOTECS_2026
## Структура проекта

```
INFOTECS_2026/
├── API/                          # API модуль
│   ├── __init__.py
│   ├── api_client.py             # Клиент для работы с open-meteo
│   └── routs/                    
│       ├── __init__.py
│       ├── pydantic_models.py    # Pydantic модели
│       └── weather.py            # роутер погоды
├── DataBase/                     # Модуль базы данных
│   ├── __init__.py
│   ├── core/                    
│   │   ├── __init__.py
│   │   └── db_connection.py      # конект к БД
│   ├── models/                   # SQLAlchemy модели
│   │   ├── __init__.py
│   │   ├── city_model.py         # ORM одель города
│   │   └── weather_model.py      # ORM модель погоды
│   └── repositories/             
│       ├── __init__.py
│       └── city_repo.py          # Репозиторий для работы с городами
├── data/                         
│   └── DB.db                     # SQLite база данных
├── tests/                        # Unit тесты
│   ├── __init__.py
│   ├── requirements.txt          # Зависимости для тестов
│   └── test_weather_api.py       # Тесты API эндпоинтов
├── script.py                     # Главный файл приложения
├── weather_updater.py            # Фоновый процесс обновления погоды
├── requirements.txt              # Зависимости проекта
└── README.md                     # Документация проекта
```

## Быстрый старт

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Запуск приложения

```bash
python script.py
```

Приложение будет доступно по адресу: `http://127.0.0.1:8000`

### Документация API
- Swagger UI: `http://127.0.0.1:8000/docs`

## API Эндпоинты


### 1. Получение погоды по координатам

**GET** `/weather/weather-by-coordinates`

**Параметры:** `latitude` (float), `longitude` (float)

```bash
curl -X GET "http://127.0.0.1:8000/weather/weather-by-coordinates?latitude=55.7558&longitude=37.6173"
```

---

### 2. Добавление города

**POST** `/weather/add-city`

**Параметры:** `name` (string), `latitude` (float), `longitude` (float)

```bash
curl -X POST "http://127.0.0.1:8000/weather/add-city?name=Moscow&latitude=55.7558&longitude=37.6173"
```

---

### 3. Получение списка всех городов с погодой

**GET** `/weather/all-cities`

```bash
curl -X GET "http://127.0.0.1:8000/weather/all-cities"
```

---

### 4. Получение погоды по названию города и времени

**GET** `/weather/weather-by-city-name-and-time`

**Параметры:** `city_name` (string), `time` (string), `parameters` (array, опционально)

Доступные параметры: `temperature`, `humidity`, `wind_speed`, `precipitation`

```bash
curl -X GET "http://127.0.0.1:8000/weather/weather-by-city-name-and-time?city_name=Moscow&time=2024-01-01%2012:00&parameters=temperature&parameters=humidity"
```

---

### 5. Проверка здоровья сервиса

**GET** `/weather/health`

```bash
curl -X GET "http://127.0.0.1:8000/weather/health"
```

---
## Запуск тестов

Для запуска тестов установите зависимости из `tests/requirements.txt`:

```bash
pip install -r tests/requirements.txt
```

Затем запустите тесты:

```bash
pytest tests/
```
---
## Техническое Задание

Проект созданный в рамках тестового задания стажировки INFOTECS 2026 "Python Разработчик", см. файл [Тестовое задание.pdf](data/Тестовое_задание.pdf) для деталей

---

## 📝 Лицензия

Этот проект лицензирован под MIT License - см. файл [LICENSE](LICENSE) для деталей.

---

## 👥 Авторы

- **[reneget_](https://github.com/reneget)**

---