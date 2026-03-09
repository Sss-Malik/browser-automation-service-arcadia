"""
Central configuration for the application.
Uses pydantic-settings for env-based config.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Redis (used by arq for task queue + results)
    redis_url: str = "redis://localhost:6379/1"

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

    words_for_password: list[str] = [
        "apple", "banana", "cherry", "orange", "tomato", "grape", "mango",
        "sunset", "cloud", "river", "forest", "ocean", "mountain",
        "shadow", "light", "storm", "rain", "flame", "stone", "leaf",
        "tree", "snow", "wind", "star", "moon", "seed", "rose", "lava", "wave", "dust",
        "pearl", "beach", "bloom", "crash", "flint", "breeze", "grass", "coral", "plume", "spark",
        "thunder", "desert", "valley", "island", "planet", "stream", "meadow", "horizon", "tunnel", "harbor",
        "table", "phone", "marker", "plane", "console"
    ]

    words_for_username: list[str] = [
        "nova", "zen", "luna", "flux", "orbit",
        "byte", "echo", "pixel", "vibe", "astro",
        "spark", "dash", "neo", "rift", "zeno"
    ]

    laravel_webhook_url: str
    laravel_webhook_secret: str

    class Config:
        env_file = ".env"


settings = Settings()
