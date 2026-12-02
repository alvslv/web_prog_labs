# Лабораторная работа 6: Аутентификация и работа с базой данных

## Что реализовано
- Регистрация и вход (JWT, HS256), токен живёт 1 час
- Пароли хэшируются pbkdf2 + соль (в БД нет открытых паролей)
- Защищённые endpoints /profile (GET, PUT) — нужен JWT, иначе 401
- SQLite, параметризованные запросы (защита от SQL-инъекций)
- Миграции схемы БД: migrations/001_init.sql, применяются при старте
- Конфигурация через окружение: DATABASE_PATH, SECRET_KEY, TOKEN_TTL

## Запуск локально
uvicorn app.main:app --reload --port 8000

## Запуск в Docker
docker compose up --build

## Endpoints
- POST /auth/register — регистрация (201 / 409 / 422)
- POST /auth/login — вход, возвращает access_token (200 / 401)
- GET /users — список пользователей (публичный)
- GET /profile — свой профиль (200 / 401)
- PUT /profile — изменение своего профиля (200 / 401)

## Как проверить в Swagger (/docs)
1. POST /auth/register — создать пользователя
2. POST /auth/login — получить access_token
3. Кнопка Authorize (сверху) — вставить токен
4. GET /profile — вернёт профиль; без токена — 401
