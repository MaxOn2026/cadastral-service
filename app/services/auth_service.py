from fastapi import HTTPException, status

from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.security import verify_password, get_password_hash, create_access_token
from app.schemas.security import UserCreate, UserInDB


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, user_data: UserCreate) -> User:

        # Проверка уникальности username
        existing_user = await self.user_repo.get_by_username(user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exists"
            )

        # Проверка уникальности email (если указан)
        if user_data.email:
            existing_email = await self.user_repo.get_by_email(user_data.email)
            if existing_email:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this email already exists"
                )

        # Хешируем пароль и сохраняем
        hashed_password = get_password_hash(user_data.password)

        user = await self.user_repo.create({
            "username": user_data.username,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "hashed_password": hashed_password,
        })

        return user

    async def authenticate(self, username: str, password: str) -> str:

        # Ищем пользователя
        user = await self.user_repo.get_by_username(username)

        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Создаём токен
        access_token = create_access_token(data={"sub": user.username})

        return access_token