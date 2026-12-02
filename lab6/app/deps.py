from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db import get_connection
from app.repositories.user_repository import UserRepository
from app.security import decode_token
from app.services.auth_service import AuthService

bearer = HTTPBearer(auto_error=False)


def get_service():
    conn = get_connection()
    try:
        yield AuthService(UserRepository(conn))
    finally:
        conn.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    service: AuthService = Depends(get_service),
) -> dict:
    """Защита endpoint'ов: без валидного JWT -> 401."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = decode_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return service.get_profile(user_id)
