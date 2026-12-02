import logging
import re

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

# --- Логирование: ошибки будут писаться в консоль ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("lab3")

app = FastAPI(
    title="Lab 3 — Validation & Error Handling",
    description="CRUD API с валидацией, бизнес-правилами и единым форматом ошибок",
    version="1.0.0",
)


# --- Единый формат ошибки: {"error": {"code", "message", "details"}} ---
def error_response(status_code: int, code: str, message: str, details=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
            }
        },
    )


# --- Схема с валидацией входных данных ---
class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str
    age: int = Field(ge=0, le=150)  # диапазон: от 0 до 150 лет

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        # простая проверка формата email (без внешних библиотек)
        if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", v):
            raise ValueError("invalid email format")
        return v.lower()


class User(UserBase):
    id: int


users: dict[int, User] = {}
next_id = 1


# --- Обработчики ошибок ---

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning("HTTP %s on %s %s: %s", exc.status_code, request.method, request.url.path, exc.detail)
    return error_response(exc.status_code, "http_error", str(exc.detail))


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Ошибка валидации входных данных -> 422 с понятным описанием полей
    details = [
        {"field": ".".join(str(p) for p in err["loc"][1:]), "message": err["msg"]}
        for err in exc.errors()
    ]
    logger.warning("Validation error on %s %s: %s", request.method, request.url.path, details)
    return error_response(422, "validation_error", "Invalid input data", details)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Любая непредвиденная ошибка -> 500, без утечки внутренностей наружу
    logger.error("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
    return error_response(500, "internal_error", "Internal server error")


# --- Endpoints ---

@app.get("/users", response_model=list[User], tags=["users"])
def list_users():
    return list(users.values())


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED, tags=["users"])
def create_user(user: UserBase):
    global next_id

    # Бизнес-правило: email должен быть уникальным -> 409 Conflict
    if any(u.email == user.email for u in users.values()):
        raise HTTPException(status_code=409, detail="User with this email already exists")

    new_user = User(id=next_id, **user.model_dump())
    users[next_id] = new_user
    next_id += 1
    logger.info("Created user id=%s email=%s", new_user.id, new_user.email)
    return new_user


@app.get("/users/{user_id}", response_model=User, tags=["users"])
def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[user_id]


@app.put("/users/{user_id}", response_model=User, tags=["users"])
def update_user(user_id: int, user: UserBase):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    # Бизнес-правило при обновлении: email не должен принадлежать другому пользователю
    if any(u.email == user.email and u.id != user_id for u in users.values()):
        raise HTTPException(status_code=409, detail="User with this email already exists")

    updated = User(id=user_id, **user.model_dump())
    users[user_id] = updated
    logger.info("Updated user id=%s", user_id)
    return updated


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["users"])
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    del users[user_id]
    logger.info("Deleted user id=%s", user_id)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
