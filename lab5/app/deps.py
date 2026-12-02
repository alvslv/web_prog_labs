from app.db import get_connection
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


def get_service():
    """FastAPI вызывает эту функцию на каждый запрос:
    создаётся подключение к БД -> репозиторий -> сервис.
    Зависимости 'внедряются' в обработчик через Depends."""
    conn = get_connection()
    try:
        repo = UserRepository(conn)
        yield UserService(repo)
    finally:
        conn.close()
