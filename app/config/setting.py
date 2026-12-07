
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class PingSettings(BaseModel):
    count: int = Field(default=1, ge=1)
    timeout: float = Field(default=2.0, gt=0)
    privileged: bool = False


class MonitoringSettings(BaseModel):
    ping: PingSettings
    concurrency: int = Field(default=100, ge=1)


class DatabasePoolSettings(BaseModel):
    size: int = Field(default=10, ge=1)
    max_overflow: int = Field(default=20, ge=0)
    echo: bool = False


class DatabaseSettings(BaseModel):
    pool: DatabasePoolSettings


class JwtSettings(BaseModel):
    algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, ge=1)
    refresh_token_expire_days: int = Field(default=7, ge=1)


class ApplicationSettings(BaseModel):
    monitoring: MonitoringSettings
    database: DatabaseSettings
    jwt: JwtSettings


class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    JWT_SECRET_KEY: SecretStr = Field(min_length=32)
    INIT_ADMIN_LOGIN: str
    INIT_ADMIN_PASSWORD: str
    INIT_ADMIN_FIO: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def database_url(self) -> str:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME
        ).render_as_string(hide_password=False)


def load_application_settings() -> ApplicationSettings:
    config_path = Path(__file__).resolve().parents[2] / "application.yaml"

    with config_path.open("r", encoding="utf-8") as file:
        config_data = yaml.safe_load(file)

    return ApplicationSettings.model_validate(config_data)


settings = Settings()
application_settings = load_application_settings()