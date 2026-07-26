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
        409: {"description": "User already exists"},
    }
)
async def register(
        user_data: UserCreate,
        auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.register(user_data)


@router.post(
    "/token",
    response_model=Token,
    summary="Get JWT token",
    responses={
        200: {"description": "Токен успешно создан"},
        401: {"description": "Неверные учётные данные"},
    }
)
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        auth_service: AuthService = Depends(get_auth_service),
) -> Token:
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
        200: {"description": "Данные пользователя"},
        401: {"description": "Не авторизован"},
    }
)
async def read_users_me(
        current_user: Annotated[User, Depends(get_current_active_user)],
):
    return current_user