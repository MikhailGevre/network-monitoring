
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class PingSettings(BaseModel):
    count: int = Field(default=1, ge=1)
    timeout: float = Field(default=2.0, gt=0)
    privileged: bool = False


class MonitoringSettings(BaseModel):
    ping: PingSettings
    concurrency: int = Field(default=100, ge=1)


class ApplicationSettings(BaseModel):
    monitoring: MonitoringSettings


class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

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