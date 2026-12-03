from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración cargada desde variables de entorno o archivo .env."""

    app_name: str = "Microservicio de Estudiantes - Universidad Tecnológica XYZ"
    app_version: str = "1.0.0"
    app_env: str = "development"
    database_url: str = (
        "postgresql://estudiantes_user:estudiantes_pass@localhost:5433/estudiantes_db"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
