"""
Безопасность: JWT-токены и хеширование паролей.

Предоставляет функции для создания/проверки JWT-токенов
и хеширования/проверки паролей через Argon2.
"""

from datetime import datetime, timedelta, timezone

from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings
from app.schemas.security import TokenData

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверяет, соответствует ли пароль хешу.
    
    Args:
        plain_password: Исходный пароль в открытом виде.
        hashed_password: Хеш пароля (Argon2).
    
    Returns:
        True если пароль совпадает.
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Создаёт хеш пароля через Argon2.
    
    Args:
        password: Пароль в открытом виде.
    
    Returns:
        Строка с хешем пароля.
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Создаёт JWT-токен с указанными данными.
    
    Args:
        data: Словарь с данными для кодирования (обычно {"sub": username}).
        expires_delta: Опциональное время жизни токена.
    
    Returns:
        Закодированная JWT-строка.
    """
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )


def decode_access_token(token: str) -> TokenData | None:
    """
    Декодирует и проверяет JWT-токен.
    
    Args:
        token: JWT-токен для проверки.
    
    Returns:
        TokenData если токен валиден, иначе None.
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        username = payload.get("sub")
        if username is None:
            return None
        return TokenData(username=username)
    except JWTError:
        return None