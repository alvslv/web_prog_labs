from typing import Optional

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel

app = FastAPI(
    title="Lab 2 — Users CRUD API",
    description="REST API для CRUD-операций над пользователями",
    version="1.0.0",
)


class UserBase(BaseModel):
    name: str
    email: str
    age: int


class User(UserBase):
    id: int


# Хранилище в памяти (в лабе 6 заменим на базу данных)
users: dict[int, User] = {}
next_id = 1


@app.get("/users", response_model=list[User], tags=["users"])
def list_users():
    """Получить список всех пользователей (200)."""
    return list(users.values())


@app.post(
    "/users",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    tags=["users"],
)
def create_user(user: UserBase):
    """Создать пользователя (201)."""
    global next_id
    new_user = User(id=next_id, **user.model_dump())
    users[next_id] = new_user
    next_id += 1
    return new_user


@app.get("/users/{user_id}", response_model=User, tags=["users"])
def get_user(user_id: int):
    """Получить пользователя по id (200) или 404, если не найден."""
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[user_id]


@app.put("/users/{user_id}", response_model=User, tags=["users"])
def update_user(user_id: int, user: UserBase):
    """Обновить пользователя (200) или 404."""
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    updated = User(id=user_id, **user.model_dump())
    users[user_id] = updated
    return updated


@app.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["users"],
)
def delete_user(user_id: int):
    """Удалить пользователя (204) или 404."""
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    del users[user_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
