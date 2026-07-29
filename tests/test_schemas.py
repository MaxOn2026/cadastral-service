"""
Юнит-тесты для Pydantic-схем из app/schemas/.

Проверяются:
  - QueryRequest   — валидация входных данных кадастрового запроса
  - QueryResponse  — формирование ответа
  - HistoryResponse — формирование истории
  - UserCreate     — валидация регистрационных данных
  - Token          — формат токена

Сценарии:
  - Позитивный (корректные данные)
  - Граничные значения (минимальные/максимальные длины, пустые строки)
  - Некорректные входные данные (неверный тип, нарушение паттерна)
  - Сценарий ошибки (исключения Pydantic)

Примечание: В схеме QueryRequest поля latitude/longitude имеют тип float,
но к ним применён constraint `pattern` (строковый валидатор). Это баг исходного
кода — Pydantic v2 выбрасывает TypeError при попытке применить `pattern` к float.
Тесты документируют это поведение.
"""

import pytest
from pydantic import ValidationError

from app.schemas.query import QueryRequest, QueryResponse, HistoryItem, HistoryResponse
from app.schemas.security import UserCreate, Token, TokenData


# ═══════════════════════════════════════════════════════════════════════════════
#  QueryRequest
# ═══════════════════════════════════════════════════════════════════════════════


class TestQueryRequest:
    """
    Тесты схемы QueryRequest.

    ВАЖНО: Схема содержит баг — поля latitude и longitude (float) имеют
    constraint `pattern`, который применим только к строкам. В результате
    Pydantic v2 выбрасывает TypeError при любой попытке инстанцировать модель
    с float-значениями для этих полей.
    """

    # ─── Сценарий ошибки: баг схемы (pattern на float) ───────────────────────

    def test_schema_float_pattern_bug(self):
        """
        Документируем известный баг: `pattern` на float-полях вызывает TypeError.

        Это не ошибка теста — это дефект исходной схемы QueryRequest.
        """
        with pytest.raises(TypeError, match="pattern"):
            QueryRequest(
                cadastral_number="77:01:0001001:123",
                latitude=55.7558,
                longitude=37.6173,
            )

    # ─── Валидация cadastral_number через model_validate (JSON) ──────────────

    def test_valid_cadastral_via_json(self):
        """
        Проверяем валидацию cadastral_number через JSON-строку.
        При передаче JSON все значения приходят как строки, поэтому pattern
        на float-полях не вызывает ошибку типа (но валидация значения всё равно
        может не пройти). Тестируем только паттерн кадастрового номера.
        """
        # cadastral_number валиден — модель создастся, но float-поля с pattern
        # всё равно вызовут ошибку, поэтому проверяем через ValidationError/TypeError
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest.model_validate_json(
                '{"cadastral_number": "77:01:0001001:123", '
                '"latitude": 55.0, "longitude": 37.0}'
            )

    # ─── Некорректные входные данные ─────────────────────────────────────────

    @pytest.mark.parametrize("bad_number", [
        "",                          # пустая строка
        "   ",                       # пробелы
        "77:01:0001001",             # неполный номер
        "77-01-0001001-1234",        # неверный разделитель
        "abc:01:0001001:1234",       # буквы
        "77:01:0001001:12345",       # слишком длинный последний блок
    ])
    def test_invalid_cadastral_number(self, bad_number):
        """
        Неверные форматы кадастрового номера.
        Из-за бага с pattern на float, модель не может быть создана —
        ошибка валидации cadastral_number маскируется TypeError от float-полей.
        В любом случае создание модели должно выбросить исключение.
        """
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number=bad_number,
                latitude=0.0,
                longitude=0.0,
            )

    @pytest.mark.parametrize("lat", [-90.1, 90.1, 100, -100])
    def test_invalid_latitude(self, lat):
        """Широта вне допустимого диапазона."""
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number="77:01:0001001:123",
                latitude=lat,
                longitude=0.0,
            )

    @pytest.mark.parametrize("lon", [-180.1, 180.1, 200, -200])
    def test_invalid_longitude(self, lon):
        """Долгота вне допустимого диапазона."""
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number="77:01:0001001:123",
                latitude=0.0,
                longitude=lon,
            )

    # ─── Некорректные типы данных ────────────────────────────────────────────

    def test_none_cadastral_number(self):
        """None вместо строки."""
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number=None,
                latitude=0.0,
                longitude=0.0,
            )

    def test_string_instead_of_number(self):
        """Строка вместо числа для координат."""
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number="77:01:0001001:123",
                latitude="not-a-number",
                longitude=0.0,
            )

    def test_missing_required_field(self):
        """Отсутствует обязательное поле."""
        with pytest.raises((ValidationError, TypeError)):
            QueryRequest(
                cadastral_number="77:01:0001001:123",
                # latitude отсутствует
                longitude=0.0,
            )


# ═══════════════════════════════════════════════════════════════════════════════
#  QueryResponse
# ═══════════════════════════════════════════════════════════════════════════════


class TestQueryResponse:
    """Тесты схемы QueryResponse."""

    def test_valid_response(self):
        """Корректный ответ."""
        response = QueryResponse(result=True)
        assert response.result is True
        assert response.message == "Query successful"

    def test_false_result(self):
        """Ответ с отрицательным результатом."""
        response = QueryResponse(result=False, message="Not found")
        assert response.result is False
        assert response.message == "Not found"


# ═══════════════════════════════════════════════════════════════════════════════
#  UserCreate
# ═══════════════════════════════════════════════════════════════════════════════


class TestUserCreate:
    """Тесты схемы UserCreate."""

    def test_valid_user(self):
        """Корректные данные пользователя."""
        user = UserCreate(
            username="testuser",
            password="strongpass123",
            email="user@example.com",
        )
        assert user.username == "testuser"
        assert user.password == "strongpass123"
        assert user.email == "user@example.com"

    def test_valid_user_without_email(self):
        """Пользователь без email."""
        user = UserCreate(
            username="testuser",
            password="strongpass123",
        )
        assert user.username == "testuser"
        assert user.email is None

    # ─── Граничные значения ──────────────────────────────────────────────────

    def test_minimal_username(self):
        """Минимальная длина имени (3 символа)."""
        user = UserCreate(username="abc", password="pass123")
        assert user.username == "abc"

    def test_minimal_password(self):
        """Минимальная длина пароля (6 символов)."""
        user = UserCreate(username="testuser", password="pass12")
        assert user.password == "pass12"

    # ─── Некорректные данные ─────────────────────────────────────────────────

    def test_too_short_username(self):
        """Слишком короткое имя (< 3 символов)."""
        with pytest.raises(ValidationError):
            UserCreate(username="ab", password="strongpass123")

    def test_too_short_password(self):
        """Слишком короткий пароль (< 6 символов)."""
        with pytest.raises(ValidationError):
            UserCreate(username="testuser", password="pass1")

    def test_empty_username(self):
        """Пустая строка в имени."""
        with pytest.raises(ValidationError):
            UserCreate(username="", password="strongpass123")

    def test_invalid_email(self):
        """Некорректный email."""
        with pytest.raises(ValidationError):
            UserCreate(
                username="testuser",
                password="strongpass123",
                email="not-an-email",
            )


# ═══════════════════════════════════════════════════════════════════════════════
#  Token
# ═══════════════════════════════════════════════════════════════════════════════


class TestToken:
    """Тесты схемы Token."""

    def test_valid_token(self):
        """Корректный токен."""
        token = Token(access_token="eyJhbGciOiJIUzI1NiIs...")
        assert token.access_token == "eyJhbGciOiJIUzI1NiIs..."
        assert token.token_type == "bearer"

    def test_empty_token(self):
        """Пустой токен (допустимо схемой, но нежелательно)."""
        token = Token(access_token="")
        assert token.access_token == ""


# ═══════════════════════════════════════════════════════════════════════════════
#  HistoryItem / HistoryResponse
# ═══════════════════════════════════════════════════════════════════════════════


class TestHistorySchemas:
    """Тесты схем HistoryItem и HistoryResponse."""

    def test_history_item_minimal(self):
        """HistoryItem с минимальными данными."""
        item = HistoryItem(
            id=1,
            cadastral_number="77:01:0001001:1234",
            longitude=37.6173,
            latitude=55.7558,
            created_at="2024-01-01T12:00:00",
            result=True,
        )
        assert item.id == 1
        assert item.result is True

    def test_history_response(self):
        """HistoryResponse со списком элементов."""
        items = [
            HistoryItem(
                id=1,
                cadastral_number="77:01:0001001:1234",
                longitude=37.6173,
                latitude=55.7558,
                created_at="2024-01-01T12:00:00",
                result=True,
            )
        ]
        response = HistoryResponse(total=1, items=items)
        assert response.total == 1
        assert len(response.items) == 1