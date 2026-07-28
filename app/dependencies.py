"""
Зависимости FastAPI для dependency injection.

Предоставляет функции для получения сервисов, репозиториев и сессий БД.
Также содержит зависимости для аутентификации через JWT.
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.security import oauth2_scheme, decode_access_token
from app.repositories.user_repo import UserRepository
from app.services.auth_service import AuthService
from app.services.query_service import QueryService
from app.repositories.query_repo import QueryRepository


def get_query_repository(session: AsyncSession = Depends(get_db)):
    """Возвращает экземпляр QueryRepository для текущей сессии БД."""
    return QueryRepository(session)


def get_query_service(repo=Depends(get_query_repository)):
    """Возвращает экземпляр QueryService с зависимым репозиторием."""
    return QueryService(repo)


def get_user_repository(session: AsyncSession = Depends(get_db)):
    """Возвращает экземпляр UserRepository для текущей сессии БД."""
    return UserRepository(session)


def get_auth_service(user_repo=Depends(get_user_repository)):
    """Возвращает экземпляр AuthService с зависимым репозиторием."""
    return AuthService(user_repo)


async def get_current_user(
        token: str = Depends(oauth2_scheme),
        user_repo: UserRepository = Depends(get_user_repository),
):
    """
    Получение текущего пользователя по JWT-токену.
    
    Извлекает токен из заголовка Authorization, декодирует его,
    находит пользователя в БД по username из payload.
    
    Raises:
        HTTPException: 401 если токен невалиден или пользователь не найден.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить учётные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = decode_access_token(token)
    if token_data is None:
        raise credentials_exception

    user = await user_repo.get_by_username(token_data.username)
    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(
        current_user=Depends(get_current_user),
):
    """
    Проверка, что пользователь активен (не заблокирован).
    
    Raises:
        HTTPException: 403 если пользователь заблокирован.
    """
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь заблокирован"
        )
    return current_user