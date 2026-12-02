from app.repositories.user_repository import UserRepository
from app.schemas import LoginRequest, RegisterRequest
from app.security import create_token, hash_password, verify_password


class ConflictError(Exception):
    pass


class AuthError(Exception):
    pass


class NotFoundError(Exception):
    pass


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def register(self, data: RegisterRequest) -> dict:
        if self.repo.get_by_email(data.email) is not None:
            raise ConflictError("User with this email already exists")
        return self.repo.create(data.name, data.email, data.age, hash_password(data.password))

    def login(self, data: LoginRequest) -> str:
        user = self.repo.get_by_email(data.email.lower())
        # Одинаковое сообщение при несуществующем email и неверном пароле —
        # чтобы нельзя было узнать, какие email зарегистрированы
        if user is None or not verify_password(data.password, user["password_hash"]):
            raise AuthError("Invalid email or password")
        return create_token(user["id"])

    def get_profile(self, user_id: int) -> dict:
        user = self.repo.get(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    def update_profile(self, user_id: int, name: str, age: int) -> dict:
        if self.repo.get(user_id) is None:
            raise NotFoundError("User not found")
        return self.repo.update_profile(user_id, name, age)
