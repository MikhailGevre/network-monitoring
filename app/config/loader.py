
from pathlib import Path

import yaml

from app.config.setting import (ApplicationSettings,Settings)


CONFIG_PATH = Path(__file__).resolve().parents[2] / "application.yaml"


def load_application_settings(path: Path = CONFIG_PATH) -> ApplicationSettings:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    return ApplicationSettings.model_validate(data)


def load_settings() -> Settings:
    return Settings()


def load_config() -> tuple[Settings, ApplicationSettings]:
    return load_settings(), load_application_settings()