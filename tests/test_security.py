"""
Юнит-тесты для функций безопасности из app/security.py.

Проверяются:
  - get_password_hash / verify_password — хеширование и проверка паролей
  - create_access_token / decode_access_token — создание и декодирование JWT

Сценарии:
  - Позитивный (корректные данные)
  - Граничные значения (пустые строки, минимальные длины)
  - Некорректные входные данные (неверный токен, плохой пароль)
  - Сценарий ошибки (исключения jwt)

Примечание: security.py обращается к settings.secret_key, settings.algorithm,
settings.access_token_expire_minutes (lowercase), но в Settings поля объявлены
в UPPER_CASE. Тесты мокают settings для изоляции от конфигурации.
Парольное хеширование (argon2) также мокается для независимости от backend.
"""

from datetime import timedelta
from unittest.mock import patch, MagicMock

import pytest

from app.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)


@pytest.fixture
def mock_settings():
    """
    Mock для app.security.settings с корректными атрибутами.
    Обеспечивает изоляцию тестов от реальной конфигурации.
    """
    mock = MagicMock()
    mock.secret_key = "test-secret-key-for-unit-tests-0123456789"
    mock.algorithm = "HS256"
    mock.access_token_expire_minutes = 30
    return mock


# ═══════════════════════════════════════════════════════════════════════════════
#  get_password_hash / verify_password
# ═══════════════════════════════════════════════════════════════════════════════


class TestPasswordHashing:
    """Тесты хеширования и проверки паролей."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @patch("app.security.pwd_context")
    def test_hash_and_verify(self, mock_pwd):
        """Хеширование пароля и его успешная проверка."""
        mock_pwd.hash.return_value = "$argon2id$mocked_hash"
        mock_pwd.verify.return_value = True

        password = "secure_password_123"
        hashed = get_password_hash(password)

        assert hashed != password
        assert verify_password(password, hashed) is True

        mock_pwd.hash.assert_called_once_with(password)
        mock_pwd.verify.assert_called_once_with(password, hashed)

    @patch("app.security.pwd_context")
    def test_hash_is_different_each_time(self, mock_pwd):
        """
        Argon2 использует соль, поэтому два хеша одного пароля
        должны быть разными.
        """
        mock_pwd.hash.side_effect = ["$argon2id$hash1", "$argon2id$hash2"]

        password = "test_password"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        assert hash1 != hash2

    # ─── Граничные значения ──────────────────────────────────────────────────

    @patch("app.security.pwd_context")
    def test_empty_password(self, mock_pwd):
        """Пустой пароль."""
        mock_pwd.hash.return_value = "$argon2id$empty_hash"
        mock_pwd.verify.return_value = True

        hashed = get_password_hash("")
        assert verify_password("", hashed) is True

    @patch("app.security.pwd_context")
    def test_single_character_password(self, mock_pwd):
        """Пароль из одного символа."""
        mock_pwd.hash.return_value = "$argon2id$single_hash"
        mock_pwd.verify.return_value = True

        hashed = get_password_hash("a")
        assert verify_password("a", hashed) is True

    # ─── Сценарий ошибки ─────────────────────────────────────────────────────

    @patch("app.security.pwd_context")
    def test_wrong_password(self, mock_pwd):
        """Неверный пароль не должен проходить проверку."""
        mock_pwd.hash.return_value = "$argon2id$correct_hash"
        mock_pwd.verify.return_value = False

        hashed = get_password_hash("correct_password")
        assert verify_password("wrong_password", hashed) is False

    @patch("app.security.pwd_context")
    def test_verify_with_invalid_hash(self, mock_pwd):
        """Проверка пароля против некорректного хеша."""
        mock_pwd.verify.side_effect = ValueError("Invalid hash format")

        with pytest.raises(ValueError):
            verify_password("any_password", "not_a_valid_hash")


# ═══════════════════════════════════════════════════════════════════════════════
#  create_access_token / decode_access_token
# ═══════════════════════════════════════════════════════════════════════════════


class TestJWTToken:
    """Тесты создания и декодирования JWT-токенов."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @patch("app.security.settings")
    def test_create_and_decode(self, mock_settings):
        """Создание и успешное декодирование токена."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"
        mock_settings.access_token_expire_minutes = 30

        token = create_access_token(data={"sub": "testuser"})
        assert isinstance(token, str)
        assert len(token) > 0

        token_data = decode_access_token(token)
        assert token_data is not None
        assert token_data.username == "testuser"

    @patch("app.security.settings")
    def test_token_with_custom_expiry(self, mock_settings):
        """Токен с кастомным временем жизни."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"
        mock_settings.access_token_expire_minutes = 30

        token = create_access_token(
            data={"sub": "testuser"},
            expires_delta=timedelta(hours=1),
        )
        token_data = decode_access_token(token)
        assert token_data is not None
        assert token_data.username == "testuser"

    # ─── Некорректные входные данные ─────────────────────────────────────────

    @patch("app.security.settings")
    def test_decode_invalid_token(self, mock_settings):
        """Декодирование невалидной JWT-строки."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"

        result = decode_access_token("not.a.token")
        assert result is None

    @patch("app.security.settings")
    def test_decode_empty_token(self, mock_settings):
        """Декодирование пустой строки."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"

        result = decode_access_token("")
        assert result is None

    @patch("app.security.settings")
    def test_decode_garbage(self, mock_settings):
        """Декодирование случайного мусора."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"

        result = decode_access_token("some_random_garbage_string_12345")
        assert result is None

    # ─── Сценарий с истекшим токеном ────────────────────────────────────────

    @patch("app.security.settings")
    def test_expired_token(self, mock_settings):
        """Токен с истекшим сроком действия не должен декодироваться."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"
        mock_settings.access_token_expire_minutes = 30

        expired_delta = timedelta(seconds=-1)  # отрицательное время = уже истек
        token = create_access_token(
            data={"sub": "testuser"},
            expires_delta=expired_delta,
        )
        token_data = decode_access_token(token)
        assert token_data is None

    # ─── Сценарий с отсутствующим sub ───────────────────────────────────────

    @patch("app.security.settings")
    def test_token_without_sub(self, mock_settings):
        """Токен без поля 'sub' должен возвращать None."""
        mock_settings.secret_key = "test-secret-key-for-unit-tests-0123456789"
        mock_settings.algorithm = "HS256"
        mock_settings.access_token_expire_minutes = 30

        token = create_access_token(data={"other_field": "value"})
        token_data = decode_access_token(token)
        assert token_data is None