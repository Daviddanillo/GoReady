import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_version: str
    log_level: str


def get_settings() -> Settings:
    return Settings(
        app_version=os.getenv("APP_VERSION", "dev"),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
