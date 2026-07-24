from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    LOCAL_DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file="/home/maxon/Программирование/cadastr_service/.env",
        env_file_encoding="utf-8"
)

settings = Settings()