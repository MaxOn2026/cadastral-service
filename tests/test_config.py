"""
Юнит-тесты для конфигурации приложения из app/config.py.

Проверяется валидация Settings:
  - Пустой SECRET_KEY
  - Слишком короткий SECRET_KEY
  - Известный слабый SECRET_KEY
  - Корректный SECRET_KEY

Сценарии:
  - Позитивный (корректный ключ)
  - Граничные значения (ровно 32 символа)
  - Сценарий ошибки (пустой, короткий, слабый ключ)
"""

import pytest

from app.config import Settings, KNOWN_WEAK_KEYS


class TestSettingsValidation:
    """Тесты для валидации Settings."""

    VALID_ENV = {
        "SECRET_KEY": "a" * 32,
        "DATABASE_URL": "sqlite:///test.db",
        "LOCAL_DATABASE_URL": "sqlite+aiosqlite:///test.db",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
        "REFRESH_TOKEN_EXPIRE_DAYS": "7",
    }

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    def test_valid_settings(self):
        """Корректные настройки проходят валидацию."""
        settings = Settings(**self.VALID_ENV)
        assert settings.SECRET_KEY == "a" * 32
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 30
        assert settings.REFRESH_TOKEN_EXPIRE_DAYS == 7

    def test_longer_secret_key(self):
        """Длинный секретный ключ (больше 32 символов)."""
        env = {**self.VALID_ENV, "SECRET_KEY": "b" * 64}
        settings = Settings(**env)
        assert len(settings.SECRET_KEY) == 64

    # ─── Граничные значения ──────────────────────────────────────────────────

    def test_minimal_valid_key_length(self):
        """Ровно 32 символа — минимальная длина."""
        env = {**self.VALID_ENV, "SECRET_KEY": "c" * 32}
        settings = Settings(**env)  # не должно быть ошибки
        assert len(settings.SECRET_KEY) == 32

    # ─── Некорректные данные / Сценарий ошибки ───────────────────────────────

    def test_empty_secret_key(self):
        """Пустой SECRET_KEY выбрасывает ValueError."""
        env = {**self.VALID_ENV, "SECRET_KEY": ""}
        with pytest.raises(ValueError, match="SECRET_KEY не может быть пустым"):
            Settings(**env)

    def test_whitespace_secret_key(self):
        """SECRET_KEY из пробелов считается пустым."""
        env = {**self.VALID_ENV, "SECRET_KEY": "   "}
        with pytest.raises(ValueError, match="SECRET_KEY не может быть пустым"):
            Settings(**env)

    def test_too_short_secret_key(self):
        """Короткий SECRET_KEY (меньше 32 символов)."""
        env = {**self.VALID_ENV, "SECRET_KEY": "short"}
        with pytest.raises(ValueError, match="SECRET_KEY слишком короткий"):
            Settings(**env)

    @pytest.mark.parametrize("weak_key", list(KNOWN_WEAK_KEYS))
    def test_known_weak_keys_rejected(self, weak_key):
        """
        Известные слабые ключи должны быть отклонены.

        Все ключи из KNOWN_WEAK_KEYS короче 32 символов, поэтому валидатор
        длины срабатывает первым. В любом случае ключ должен быть отклонён.
        """
        env = {**self.VALID_ENV, "SECRET_KEY": weak_key}
        with pytest.raises(ValueError):
            Settings(**env)

    def test_weak_key_check_directly(self, monkeypatch):
        """
        Прямая проверка блока weak-key: добавляем ключ >= 32 символов
        в KNOWN_WEAK_KEYS и убеждаемся, что срабатывает именно проверка
        на слабый ключ (а не на длину).
        """
        long_weak_key = "x" * 40
        monkeypatch.setattr(
            "app.config.KNOWN_WEAK_KEYS",
            KNOWN_WEAK_KEYS | {long_weak_key},
        )
        env = {**self.VALID_ENV, "SECRET_KEY": long_weak_key}
        with pytest.raises(ValueError, match="стандартное/известное значение"):
            Settings(**env)

    def test_missing_secret_key(self):
        """
        Отсутствие SECRET_KEY выбрасывает ошибку валидации.
        Используем _env_file=None чтобы отключить чтение из .env файла.
        """
        env = {k: v for k, v in self.VALID_ENV.items() if k != "SECRET_KEY"}
        with pytest.raises(Exception):
            Settings(_env_file=None, **env)