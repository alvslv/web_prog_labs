# Лабораторная работа 8: Nginx reverse proxy и безопасность

Приложение из лабы 6 (JWT-аутентификация, SQLite, миграции),
дополненное Nginx, HTTPS и настройками безопасности.

## Структура
- app/ — FastAPI-приложение
- nginx/nginx.conf — reverse proxy, статика, HTTP и HTTPS
- nginx/static/index.html — статическая страница
- certs/ — самоподписанный SSL-сертификат
- migrations/002_add_role.sql — роль пользователя для авторизации
- docker-compose.yml — сервисы app и nginx

## Запуск
openssl req -x509 -newkey rsa:2048 -keyout certs/key.pem -out certs/cert.pem -days 365 -nodes -subj "/CN=localhost"
docker compose up --build

## Проверка
- http://localhost:8080/static/index.html — статика через Nginx
- http://localhost:8080/docs — API через reverse proxy
- https://localhost:8443/docs — API через HTTPS
- curl -k -i https://localhost:8443/users — защитные заголовки

## Авторизация (проверка прав)
GET /admin/users:
- без токена — 401
- с токеном обычного пользователя — 403
- с токеном администратора — 200

Назначить роль admin:
docker compose exec app python3 -c "import sqlite3; c=sqlite3.connect('/data/lab8.db'); c.execute(\"UPDATE users SET role='admin' WHERE email='alina@example.com'\"); c.commit()"

## Безопасность
- Параметризованные SQL-запросы — защита от SQL-инъекций
- Пароли хэшируются pbkdf2, аутентификация через JWT
- Заголовки X-Frame-Options, X-Content-Type-Options, Referrer-Policy, CSP
- CORS: разрешён только http://localhost:8080
- Проверка роли admin через require_admin
