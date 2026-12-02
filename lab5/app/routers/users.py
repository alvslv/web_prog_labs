from fastapi import APIRouter, Depends, HTTPException, status

from app.deps import get_service
from app.schemas import UserBase
from app.services.user_service import ConflictError, NotFoundError, UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def list_users(service: UserService = Depends(get_service)):
    return service.list_users()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_user(user: UserBase, service: UserService = Depends(get_service)):
    try:
        return service.create_user(user)
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/{user_id}")
def get_user(user_id: int, service: UserService = Depends(get_service)):
    try:
        return service.get_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{user_id}")
def update_user(user_id: int, user: UserBase, service: UserService = Depends(get_service)):
    try:
        return service.update_user(user_id, user)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, service: UserService = Depends(get_service)):
    try:
        service.delete_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
