from app.repositories.user_repository import UserRepository
from app.schemas import UserBase


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass


class UserService:
    """Бизнес-логика. Не знает ни про HTTP, ни про SQL —
    работает только с репозиторием."""

    def __init__(self, repo: UserRepository):
        self.repo = repo

    def list_users(self) -> list[dict]:
        return self.repo.list()

    def get_user(self, user_id: int) -> dict:
        user = self.repo.get(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    def create_user(self, data: UserBase) -> dict:
        # Бизнес-правило: email уникален
        if self.repo.get_by_email(data.email) is not None:
            raise ConflictError("User with this email already exists")
        return self.repo.create(data.name, data.email, data.age)

    def update_user(self, user_id: int, data: UserBase) -> dict:
        existing = self.repo.get(user_id)
        if existing is None:
            raise NotFoundError("User not found")
        other = self.repo.get_by_email(data.email)
        if other is not None and other["id"] != user_id:
            raise ConflictError("User with this email already exists")
        return self.repo.update(user_id, data.name, data.email, data.age)

    def delete_user(self, user_id: int) -> None:
        if self.repo.get(user_id) is None:
            raise NotFoundError("User not found")
        self.repo.delete(user_id)
