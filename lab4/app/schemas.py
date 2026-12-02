import re

from pydantic import BaseModel, Field, field_validator


class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str
    age: int = Field(ge=0, le=150)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", v):
            raise ValueError("invalid email format")
        return v.lower()


class User(UserBase):
    id: int
