"""
Конфигурация приложения.

Загружает переменные окружения из .env файла через pydantic-settings.
Все параметры доступны через глобальный объект settings.
"""

from pydantic import model_validator
from pydantic_settings import BaseSettings

KNOWN_WEAK_KEYS = {
    "secret",
    "changeme",
    "your-secret-key",
    "supersecret",
    "mysecret",
    "key",
    "secretkey",
    "your-secret-key-goes-here",
    "change-me-immediately",
    "replace-me",
    "your secret key",
}


class Settings(BaseSettings):
    """
    Параметры конфигурации приложения.

    Загружаются из .env файла и переменных окружения.
    """

    DATABASE_URL: str
    LOCAL_DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    model_config = {
        "env_file": ".env",
    }

    @model_validator(mode="after")
    def check_secret_key(self) -> "Settings":
        key = self.SECRET_KEY.strip()
        if not key:
            raise ValueError("SECRET_KEY не может быть пустым")
        if len(key) < 32:
            raise ValueError(
                f"SECRET_KEY слишком короткий ({len(key)} символов). "
                f"Минимальная рекомендуемая длина — 32 символа."
            )
        if key.lower() in KNOWN_WEAK_KEYS:
            raise ValueError(
                "SECRET_KEY использует стандартное/известное значение. "
                "Сгенерируйте уникальный ключ, например: "
                '`python -c "import secrets; print(secrets.token_urlsafe(32))"`'
            )
        return self


settings = Settings()
