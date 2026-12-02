from fastapi import APIRouter, Depends

from app.deps import get_current_user, get_service
from app.schemas import ProfileUpdate
from app.services.auth_service import AuthService

router = APIRouter(tags=["users"])


@router.get("/users")
def list_users(service: AuthService = Depends(get_service)):
    """Публичный список пользователей (без паролей!)."""
    return service.repo.list()


@router.get("/profile")
def get_profile(current_user: dict = Depends(get_current_user)):
    """Защищённый endpoint: нужен JWT. Возвращает СВОЙ профиль."""
    return current_user


@router.put("/profile")
def update_profile(
    data: ProfileUpdate,
    current_user: dict = Depends(get_current_user),
    service: AuthService = Depends(get_service),
):
    return service.update_profile(current_user["id"], data.name, data.age)
