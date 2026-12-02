from unittest.mock import Mock

import pytest

from app.schemas import UserBase
from app.services.user_service import ConflictError, NotFoundError, UserService


def make_service():
    """Сервис с ЗАМОКАННЫМ репозиторием: БД не нужна,
    тестируем только бизнес-логику."""
    repo = Mock()
    return UserService(repo), repo


# --- Обычные сценарии ---

def test_get_user_success():
    service, repo = make_service()
    repo.get.return_value = {"id": 1, "name": "Alina", "email": "a@a.com", "age": 20}

    user = service.get_user(1)

    assert user["name"] == "Alina"
    repo.get.assert_called_once_with(1)


def test_create_user_success():
    service, repo = make_service()
    repo.get_by_email.return_value = None  # email свободен
    repo.create.return_value = {"id": 1, "name": "Alina", "email": "a@a.com", "age": 20}

    data = UserBase(name="Alina", email="a@a.com", age=20)
    user = service.create_user(data)

    assert user["id"] == 1
    repo.create.assert_called_once_with("Alina", "a@a.com", 20)


# --- Ошибочные сценарии ---

def test_get_user_not_found():
    service, repo = make_service()
    repo.get.return_value = None

    with pytest.raises(NotFoundError):
        service.get_user(999)


def test_create_user_duplicate_email():
    service, repo = make_service()
    repo.get_by_email.return_value = {"id": 1}  # email уже занят

    data = UserBase(name="Alina", email="a@a.com", age=20)
    with pytest.raises(ConflictError):
        service.create_user(data)

    repo.create.assert_not_called()  # в БД не пишем


def test_delete_user_not_found():
    service, repo = make_service()
    repo.get.return_value = None

    with pytest.raises(NotFoundError):
        service.delete_user(999)

    repo.delete.assert_not_called()


def test_update_user_email_belongs_to_another():
    service, repo = make_service()
    repo.get.return_value = {"id": 1, "name": "A", "email": "a@a.com", "age": 20}
    repo.get_by_email.return_value = {"id": 2}  # этот email у ДРУГОГО пользователя

    data = UserBase(name="A", email="b@b.com", age=20)
    with pytest.raises(ConflictError):
        service.update_user(1, data)
