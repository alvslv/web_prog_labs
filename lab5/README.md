# Лабораторная работа 5: Тестирование API

Приложение из лабы 4 (слои Handler/Service/Repository, SQLite, DI),
покрытое автоматическими тестами.

## Структура
- app/ — приложение (как в лабе 4)
- tests/test_service_unit.py — unit-тесты сервиса с моками (unittest.mock)
- tests/test_api.py — API-тесты через TestClient (обычные, граничные, ошибочные)
- tests/conftest.py — тестовое окружение: временная SQLite БД, очистка перед каждым тестом

Всего 22 теста: 6 unit + 16 API.

## Запуск приложения
uvicorn app.main:app --reload --port 8000

## Запуск тестов
pip install -r requirements-dev.txt
pytest -v
pytest --cov=app --cov-report=term-missing
