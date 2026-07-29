"""
Юнит-тесты для AuthService из app/services/auth_service.py.

Проверяются:
  - register     — регистрация нового пользователя
  - authenticate — аутентификация и выдача JWT

Сценарии:
  - Позитивный (успешная регистрация / аутентификация)
  - Граничные значения (пустые строки)
  - Некорректные данные (неверный пароль, несуществующий пользователь)
  - Сценарий ошибки (HTTPException с разными кодами)
"""

from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException, status

from app.schemas.security import UserCreate
from app.services.auth_service import AuthService


# ═══════════════════════════════════════════════════════════════════════════════
#  register
# ═══════════════════════════════════════════════════════════════════════════════


class TestRegister:
    """Тесты для AuthService.register."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_register_success(self, auth_service, mock_user_repo, mocker):
        """
        Успешная регистрация пользователя.

        Ожидается, что пользователь будет создан, а методы репозитория
        get_by_username и get_by_email будут вызваны для проверки уникальности.
        """
        # Мокаем хеширование пароля (argon2 backend может быть недоступен)
        mocker.patch(
            "app.services.auth_service.get_password_hash",
            return_value="mocked_hash",
        )

        user_data = UserCreate(
            username="newuser",
            password="strongpassword123",
            email="new@example.com",
        )

        # Настройка: репозиторий возвращает созданного пользователя
        mock_user_repo.create.return_value = MagicMock()
        mock_user_repo.create.return_value.username = "newuser"

        result = await auth_service.register(user_data)

        # Проверяем, что вызывались методы проверки уникальности
        mock_user_repo.get_by_username.assert_awaited_once_with("newuser")
        mock_user_repo.get_by_email.assert_awaited_once_with("new@example.com")

        # Проверяем, что create был вызван с хешированным паролем
        mock_user_repo.create.assert_awaited_once()
        call_args = mock_user_repo.create.await_args[0][0]
        assert call_args["username"] == "newuser"
        assert call_args["email"] == "new@example.com"
        # Пароль должен быть хеширован (не совпадать с исходным)
        assert call_args["hashed_password"] == "mocked_hash"
        assert result == mock_user_repo.create.return_value

    @pytest.mark.asyncio
    async def test_register_without_email(self, auth_service, mock_user_repo, mocker):
        """Регистрация без email (опциональное поле)."""
        mocker.patch(
            "app.services.auth_service.get_password_hash",
            return_value="mocked_hash",
        )

        user_data = UserCreate(
            username="nouser",
            password="password123",
        )
        mock_user_repo.create.return_value = MagicMock()
        mock_user_repo.create.return_value.username = "nouser"

        await auth_service.register(user_data)

        # get_by_email не должен вызываться при отсутствии email
        mock_user_repo.get_by_email.assert_not_awaited()

    # ─── Сценарий ошибки: дубликат ───────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_register_duplicate_username(self, auth_service, mock_user_repo):
        """
        Попытка регистрации с уже существующим username.

        Должно выбрасываться HTTPException с кодом 409.
        """
        # Настройка: репозиторий находит пользователя (дубликат)
        mock_user_repo.get_by_username.return_value = MagicMock()

        user_data = UserCreate(
            username="existing_user",
            password="password123",
        )

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.register(user_data)

        assert exc_info.value.status_code == status.HTTP_409_CONFLICT
        assert "User already exists" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, auth_service, mock_user_repo):
        """
        Попытка регистрации с уже существующим email.

        Должно выбрасываться HTTPException с кодом 409.
        """
        mock_user_repo.get_by_email.return_value = MagicMock()

        user_data = UserCreate(
            username="unique_user",
            password="password123",
            email="existing@example.com",
        )

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.register(user_data)

        assert exc_info.value.status_code == status.HTTP_409_CONFLICT
        assert "email already exists" in exc_info.value.detail


# ═══════════════════════════════════════════════════════════════════════════════
#  authenticate
# ═══════════════════════════════════════════════════════════════════════════════


class TestAuthenticate:
    """Тесты для AuthService.authenticate."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_authenticate_success(self, auth_service, mock_user_repo, mocker):
        """
        Успешная аутентификация с корректными username и password.

        Должен вернуться JWT-токен.
        """
        # Настройка: репозиторий возвращает пользователя
        mock_user = MagicMock()
        mock_user.username = "testuser"
        mock_user.hashed_password = "$argon2id$v=19$m=..."  # заглушка
        mock_user_repo.get_by_username.return_value = mock_user

        # Мокаем verify_password, чтобы он вернул True
        mocker.patch("app.services.auth_service.verify_password", return_value=True)
        # Мокаем create_access_token, чтобы он вернул фиксированный токен
        mocker.patch(
            "app.services.auth_service.create_access_token",
            return_value="mocked_token",
        )

        token = await auth_service.authenticate("testuser", "correct_password")

        assert token == "mocked_token"
        mock_user_repo.get_by_username.assert_awaited_once_with("testuser")

    # ─── Некорректные данные ────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_authenticate_user_not_found(self, auth_service, mock_user_repo):
        """
        Аутентификация с несуществующим username.

        Должно выбрасываться HTTPException 401.
        """
        # Настройка: пользователь не найден
        mock_user_repo.get_by_username.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.authenticate("unknown_user", "any_password")

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_authenticate_wrong_password(self, auth_service, mock_user_repo, mocker):
        """
        Аутентификация с неверным паролем.

        Должно выбрасываться HTTPException 401.
        """
        mock_user = MagicMock()
        mock_user.hashed_password = "some_hash"
        mock_user_repo.get_by_username.return_value = mock_user

        # Мокаем verify_password, чтобы он вернул False
        mocker.patch("app.services.auth_service.verify_password", return_value=False)

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.authenticate("testuser", "wrong_password")

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_authenticate_empty_username(self, auth_service, mock_user_repo):
        """
        Аутентификация с пустым username.

        Должен вернуться None (пользователь не найден) → HTTPException 401.
        """
        mock_user_repo.get_by_username.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.authenticate("", "any_password")

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert exc_info.value.headers.get("WWW-Authenticate") == "Bearer"

    @pytest.mark.asyncio
    async def test_authenticate_empty_password(self, auth_service, mock_user_repo, mocker):
        """
        Аутентификация с пустым паролем при существующем пользователе.

        verify_password("", hash) скорее всего вернёт False → 401.
        """
        mock_user = MagicMock()
        mock_user.hashed_password = "some_hash"
        mock_user_repo.get_by_username.return_value = mock_user

        mocker.patch("app.services.auth_service.verify_password", return_value=False)

        with pytest.raises(HTTPException) as exc_info:
            await auth_service.authenticate("testuser", "")

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED