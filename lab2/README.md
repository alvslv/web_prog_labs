# Лабораторная работа 2: REST API для CRUD операций

## Запуск локально
pip install fastapi uvicorn "pydantic[email]"
uvicorn main:app --reload --port 8000

## Запуск в Docker
docker compose up --build

## Endpoints
- GET /users — список пользователей (200)
- POST /users — создать (201)
- GET /users/{id} — получить (200 / 404)
- PUT /users/{id} — обновить (200 / 404)
- DELETE /users/{id} — удалить (204 / 404)
- GET /docs — документация OpenAPI (Swagger)
- GET /openapi.json — спецификация OpenAPI
