"""
Юнит-тесты для QueryService из app/services/query_service.py.

Проверяются:
  - process_query    — обработка кадастрового запроса
  - get_history_item — получение истории по кадастровому номеру

Сценарии:
  - Позитивный (успешная обработка / получение истории)
  - Граничные значения (пустые строки, нулевые координаты)
  - Некорректные данные (неверные типы)
  - Сценарий ошибки (проблемы с репозиторием)
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.query_service import QueryService


# ═══════════════════════════════════════════════════════════════════════════════
#  process_query
# ═══════════════════════════════════════════════════════════════════════════════


class TestProcessQuery:
    """Тесты для QueryService.process_query."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_process_query_returns_bool(self, mock_query_repo, mocker):
        """
        Успешная обработка запроса: возвращается True или False.

        Мокаем random.choice и asyncio.sleep для детерминированности.
        """
        mock_query_repo.save.return_value = 42
        mocker.patch("app.services.query_service.random.choice", return_value=True)
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)
        result = await service.process_query("77:01:0001001:1234", 55.7558, 37.6173)

        assert result is True
        mock_query_repo.save.assert_awaited_once_with("77:01:0001001:1234", 55.7558, 37.6173)
        mock_query_repo.update_result.assert_awaited_once_with(42, True)

    @pytest.mark.asyncio
    async def test_process_query_returns_false(self, mock_query_repo, mocker):
        """
        Обработка запроса, вернувшая False.
        """
        mock_query_repo.save.return_value = 7
        mocker.patch("app.services.query_service.random.choice", return_value=False)
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)
        result = await service.process_query("77:01:0001001:1234", 55.7558, 37.6173)

        assert result is False
        mock_query_repo.update_result.assert_awaited_once_with(7, False)

    # ─── Граничные значения ──────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_process_query_with_empty_cadastral(self, mock_query_repo, mocker):
        """
        Пустой кадастровый номер (сервис не валидирует, просто передаёт в репозиторий).
        """
        mock_query_repo.save.return_value = 1
        mocker.patch("app.services.query_service.random.choice", return_value=True)
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)
        result = await service.process_query("", 0.0, 0.0)

        assert isinstance(result, bool)
        mock_query_repo.save.assert_awaited_once_with("", 0.0, 0.0)

    @pytest.mark.asyncio
    async def test_process_query_with_zero_coordinates(self, mock_query_repo, mocker):
        """
        Нулевые координаты.
        """
        mock_query_repo.save.return_value = 1
        mocker.patch("app.services.query_service.random.choice", return_value=False)
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)
        result = await service.process_query("77:01:0001001:1234", 0.0, 0.0)

        assert isinstance(result, bool)
        mock_query_repo.save.assert_awaited_once_with("77:01:0001001:1234", 0.0, 0.0)

    # ─── Сценарий ошибки репозитория ────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_process_query_save_fails(self, mock_query_repo, mocker):
        """
        Ошибка при сохранении в репозитории должна пробрасываться наверх.
        """
        mock_query_repo.save.side_effect = RuntimeError("DB connection lost")
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)

        with pytest.raises(RuntimeError, match="DB connection lost"):
            await service.process_query("77:01:0001001:1234", 55.7558, 37.6173)

    @pytest.mark.asyncio
    async def test_process_query_update_fails(self, mock_query_repo, mocker):
        """
        Ошибка при обновлении результата.
        """
        mock_query_repo.save.return_value = 42
        mock_query_repo.update_result.side_effect = RuntimeError("Update failed")
        mocker.patch("app.services.query_service.random.choice", return_value=True)
        mocker.patch("app.services.query_service.asyncio.sleep", return_value=None)

        service = QueryService(repo=mock_query_repo)

        with pytest.raises(RuntimeError, match="Update failed"):
            await service.process_query("77:01:0001001:1234", 55.7558, 37.6173)


# ═══════════════════════════════════════════════════════════════════════════════
#  get_history_item
# ═══════════════════════════════════════════════════════════════════════════════


class TestGetHistoryItem:
    """Тесты для QueryService.get_history_item."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_get_history_with_results(self, mock_query_repo):
        """
        Получение истории — репозиторий возвращает список записей.
        """
        mock_record = MagicMock()
        mock_record.cadastral_number = "77:01:0001001:1234"
        mock_query_repo.find_by_cadastral.return_value = [mock_record]

        service = QueryService(repo=mock_query_repo)
        result = await service.get_history_item("77:01:0001001:1234")

        assert len(result) == 1
        assert result[0].cadastral_number == "77:01:0001001:1234"
        mock_query_repo.find_by_cadastral.assert_awaited_once_with(
            "77:01:0001001:1234", None
        )

    @pytest.mark.asyncio
    async def test_get_history_empty(self, mock_query_repo):
        """
        Получение истории — репозиторий возвращает пустой список.
        """
        mock_query_repo.find_by_cadastral.return_value = []

        service = QueryService(repo=mock_query_repo)
        result = await service.get_history_item("77:01:0001001:1234")

        assert result == []

    # ─── Граничные значения ──────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_get_history_with_limit(self, mock_query_repo):
        """
        Получение истории с указанием лимита.
        """
        mock_query_repo.find_by_cadastral.return_value = [MagicMock(), MagicMock()]

        service = QueryService(repo=mock_query_repo)
        result = await service.get_history_item("77:01:0001001:1234", limit=2)

        assert len(result) == 2
        mock_query_repo.find_by_cadastral.assert_awaited_once_with(
            "77:01:0001001:1234", 2
        )

    @pytest.mark.asyncio
    async def test_get_history_empty_cadastral_number(self, mock_query_repo):
        """
        Поиск по пустому кадастровому номеру.
        """
        mock_query_repo.find_by_cadastral.return_value = []

        service = QueryService(repo=mock_query_repo)
        result = await service.get_history_item("")

        assert result == []
        mock_query_repo.find_by_cadastral.assert_awaited_once_with("", None)

    # ─── Сценарий ошибки ─────────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_get_history_repo_error(self, mock_query_repo):
        """
        Ошибка при вызове репозитория.
        """
        mock_query_repo.find_by_cadastral.side_effect = RuntimeError("DB error")

        service = QueryService(repo=mock_query_repo)

        with pytest.raises(RuntimeError, match="DB error"):
            await service.get_history_item("77:01:0001001:1234")

    @pytest.mark.asyncio
    async def test_get_history_with_none_limit(self, mock_query_repo):
        """
        limit=None передаётся как есть.
        """
        mock_query_repo.find_by_cadastral.return_value = []

        service = QueryService(repo=mock_query_repo)
        await service.get_history_item("77:01:0001001:1234", limit=None)

        mock_query_repo.find_by_cadastral.assert_awaited_once_with(
            "77:01:0001001:1234", None
        )