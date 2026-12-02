from fastapi import APIRouter, Depends, HTTPException, status

from app.deps import get_service
from app.schemas import LoginRequest, RegisterRequest
from app.services.auth_service import AuthError, AuthService, ConflictError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, service: AuthService = Depends(get_service)):
    try:
        return service.register(data)
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/login")
def login(data: LoginRequest, service: AuthService = Depends(get_service)):
    try:
        token = service.login(data)
        return {"access_token": token, "token_type": "bearer"}
    except AuthError as e:
        raise HTTPException(status_code=401, detail=str(e))
