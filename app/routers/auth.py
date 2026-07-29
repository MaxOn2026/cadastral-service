"""
Роутеры для аутентификации.

Содержит эндпоинты для регистрации, входа и получения данных текущего пользователя.
"""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.security import Token, UserCreate, UserResponse
from app.services.auth_service import AuthService
from app.dependencies import get_auth_service, get_current_active_user
from app.models.user import User

router = APIRouter(
    prefix="/auth",
    tags=["Authorization"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="New user registration",
    responses={
        201: {"description": "User created successfully"},
        409: {
            "description": "User already exists",
            "content": {
                "application/json": {
                    "examples": {
                        "username_exists": {
                            "summary": "Username already taken",
                            "value": {"detail": "User already exists"}
                        },
                        "email_exists": {
                            "summary": "Email already registered",
                            "value": {"detail": "User with this email already exists"}
                        }
                    }
                }
            }
        }
    }
)
async def register(
        user_data: UserCreate,
        auth_service: AuthService = Depends(get_auth_service),
):
    """
    Регистрация нового пользователя.
    
    Создаёт новую учётную запись с хешированием пароля.
    Проверяет уникальность username и email.
    
    Args:
        user_data: Данные пользователя для регистрации.
        auth_service: Сервис аутентификации.
    
    Returns:
        Данные созданного пользователя.
    """
    return await auth_service.register(user_data)


@router.post(
    "/token",
    response_model=Token,
    summary="Get JWT token",
    responses={
        200: {"description": "Token created successfully"},
        401: {
            "description": "Username or password is incorrect",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid username or password"}
                }
            }
        }
    }
)
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        auth_service: AuthService = Depends(get_auth_service),
) -> Token:
    """
    Аутентификация пользователя и получение JWT-токена.
    
    Использует OAuth2 Password Flow для получения access_token.
    
    Args:
        form_data: Форма с username и password.
        auth_service: Сервис аутентификации.
    
    Returns:
        JWT-токен для последующих запросов.
    """
    access_token = await auth_service.authenticate(
        form_data.username,
        form_data.password
    )
    return Token(access_token=access_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Current user info",
    responses={
        200: {"description": "User data"},
        401: {
            "description": "Not authorized",
            "content": {
                "application/json": {
                    "example": {"detail": "Not authorized"}
                }
            }
        }
    }
)
async def read_users_me(
        current_user: Annotated[User, Depends(get_current_active_user)],
):
    """
    Получение данных текущего авторизованного пользователя.
    
    Требует валидный JWT-токен в заголовке Authorization.
    
    Args:
        current_user: Текущий пользователь из токена.
    
    Returns:
        Данные текущего пользователя.
    """
    return current_user