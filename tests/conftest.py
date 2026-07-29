"""
Общие фикстуры и конфигурация pytest для проекта cadastr_service.

Предоставляет mock-объекты для репозиториев, сервисов и вспомогательные
фикстуры для тестирования.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio

from app.repositories.query_repo import QueryRepository
from app.repositories.user_repo import UserRepository
from app.services.query_service import QueryService
from app.services.auth_service import AuthService


# ─── Фикстуры репозиториев ───────────────────────────────────────────────────


@pytest.fixture
def mock_query_repo():
    """
    Mock-объект QueryRepository.

    Все методы репозитория заменены на AsyncMock,
    что позволяет проверять вызовы и подставлять возвращаемые значения.
    """
    repo = MagicMock(spec=QueryRepository)
    repo.save = AsyncMock(return_value=1)
    repo.update_result = AsyncMock(return_value=1)
    repo.find_by_cadastral = AsyncMock(return_value=[])
    repo.get_all = AsyncMock(return_value=[])
    return repo


@pytest.fixture
def mock_user_repo():
    """
    Mock-объект UserRepository.

    По умолчанию возвращает None для методов поиска
    (пользователь не найден), что подходит для сценария регистрации.
    """
    repo = MagicMock(spec=UserRepository)
    repo.get_by_username = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    return repo


# ─── Фикстуры сервисов ───────────────────────────────────────────────────────


@pytest.fixture
def query_service(mock_query_repo):
    """QueryService с mock-репозиторием."""
    return QueryService(repo=mock_query_repo)


@pytest.fixture
def auth_service(mock_user_repo):
    """AuthService с mock-репозиторием."""
    return AuthService(user_repo=mock_user_repo)


# ─── Вспомогательные данные ──────────────────────────────────────────────────


@pytest.fixture
def valid_cadastral_number():
    """Типичный валидный кадастровый номер."""
    return "77:01:0001001:1234"


@pytest.fixture
def valid_coordinates():
    """Типичные валидные координаты (Москва)."""
    return {"lat": 55.7558, "lon": 37.6173}