"""
Pydantic-схемы для авторизации и безопасности.

Содержит модели для создания пользователя, работы с токенами
и представления данных пользователя в системе.
"""

from pydantic import BaseModel, Field, EmailStr


class Token(BaseModel):
    """JWT-токен для аутентификации."""
    access_token: str
    token_type: str = "bearer"

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIs...",
                "token_type": "bearer"
            }
        }
    }


class TokenData(BaseModel):
    """Декодированные данные из JWT-токена."""
    username: str | None = None


class UserBase(BaseModel):
    """Базовая схема пользователя с валидацией полей."""
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr | None = None
    full_name: str | None = None


class UserCreate(UserBase):
    """Схема для создания нового пользователя."""
    password: str = Field(min_length=6, max_length=100)


class UserResponse(UserBase):
    """Схема для ответа с данными пользователя."""
    disabled: bool = False

    model_config = {"from_attributes": True}


class UserInDB(UserResponse):
    """Схема для представления пользователя в базе данных."""
    hashed_password: str