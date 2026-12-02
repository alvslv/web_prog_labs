# Лабораторная работа 4: Архитектура приложения с разделением слоёв

## Структура
- app/routers/ — Handler (HTTP-запросы/ответы)
- app/services/ — Service (бизнес-логика, бизнес-правила)
- app/repositories/ — Repository (SQL, доступ к данным)
- app/deps.py — Dependency Injection (Depends)
- app/config.py — конфигурация через переменные окружения (DATABASE_PATH, HOST, PORT)
- app/db.py — подключение к SQLite (драйвер sqlite3, параметризованные запросы)

## Запуск локально
uvicorn app.main:app --reload --port 8000

## Запуск в Docker
docker compose up --build

## Endpoints
CRUD /users (GET, POST, GET /{id}, PUT /{id}, DELETE /{id}), docs на /docs

## Лабораторная работа 5: Тестирование

- tests/test_service_unit.py — unit-тесты сервиса с моками (unittest.mock)
- tests/test_api.py — API-тесты через TestClient (обычные, граничные, ошибочные)
- Тестовая БД — временная SQLite (tests/conftest.py)

## Запуск тестов
pip install -r requirements-dev.txt
pytest -v
pytest --cov=app --cov-report=term-missing
