from fastapi import APIRouter, Depends

from app.deps import get_service, require_admin
from app.services.auth_service import AuthService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def admin_list_users(
    admin: dict = Depends(require_admin),
    service: AuthService = Depends(get_service),
):
    """Доступно только с ролью admin: без токена 401, не админу 403."""
    return service.repo.list()
