import os
import tempfile

# До импорта приложения подменяем БД на временную тестовую
os.environ["DATABASE_PATH"] = os.path.join(tempfile.gettempdir(), "lab5_test.db")

import pytest
from fastapi.testclient import TestClient

from app.db import get_connection
from app.main import app


@pytest.fixture()
def client():
    """Тестовый HTTP-клиент. Перед каждым тестом БД очищается."""
    with TestClient(app) as c:  # запускает startup -> init_db()
        conn = get_connection()
        conn.execute("DELETE FROM users")
        conn.commit()
        conn.close()
        yield c
