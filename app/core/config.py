"""
Central configuration for the application.
Uses pydantic-settings for env-based config.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # MySQL (async via aiomysql)
    database_url: str = "mysql+aiomysql://bas_user:bas_pass@localhost:3306/browser_automation"

    # Browser
    browser_headless: bool = True
    storage_state_dir: str = "./storage_states"

    # List of supported backend names
    supported_backends: list[str] = [
        "gameroom",
        "orionstars",
        "juwa",
        "milkyway",
        "ultrapanda",
        "vblink",
        "river",
        "firekirin",
        "gamevault",
        "pandamaster",
    ]

    anticaptcha_api_key: str

    class Config:
        env_file = ".env"


settings = Settings()
