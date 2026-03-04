"""
Browser lifecycle manager.

Provides a single shared Playwright browser instance.
Each task creates an isolated browser context from this shared instance.

Usage inside a Celery task:
    browser_mgr = BrowserManager()
    async with browser_mgr.new_context(storage_state=state) as context:
        page = await context.new_page()
        ...
"""

import asyncio
import json
import os
from contextlib import asynccontextmanager
from typing import Optional

from playwright.async_api import async_playwright, Browser, BrowserContext

from app.core.config import settings


class BrowserManager:
    """
    Singleton-style browser manager.

    Maintains a single Chromium browser instance. Each automation task
    should call `new_context()` to get an isolated BrowserContext.
    """

    _instance: Optional["BrowserManager"] = None
    _browser: Optional[Browser] = None
    _playwright = None
    _lock: Optional[asyncio.Lock] = None

    @classmethod
    async def get_instance(cls) -> "BrowserManager":
        """Return the singleton BrowserManager, launching the browser if needed."""
        if cls._lock is None:
            cls._lock = asyncio.Lock()
        if cls._instance is None:
            async with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
                    await cls._instance._launch()
        return cls._instance

    async def _launch(self):
        """Launch the shared Playwright browser."""
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=settings.browser_headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-extensions",
                "--disable-background-networking",
                "--disable-sync",
                "--disable-translate",
                "--disable-default-apps",
            ]
        )

    @asynccontextmanager
    async def new_context(
        self, storage_state: Optional[dict] = None
    ):
        """
        Create a new isolated browser context.

        Args:
            storage_state: Optional dict of cookies/localStorage to restore.

        Yields:
            BrowserContext – the caller is responsible for using pages within it.
        """
        kwargs = {
            "viewport": {"width": 1280, "height": 720},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
               "AppleWebKit/537.36 (KHTML, like Gecko) "
               "Chrome/120.0.0.0 Safari/537.36",
            "ignore_https_errors": True
        }
        if storage_state:
            kwargs["storage_state"] = storage_state

        context: BrowserContext = await self._browser.new_context(**kwargs)
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        try:
            yield context
        finally:
            await context.close()

    async def shutdown(self):
        """Gracefully close the browser and Playwright."""
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        BrowserManager._instance = None
        BrowserManager._browser = None


def save_storage_state_to_file(state: dict, backend_name: str) -> str:
    """Save storage state dict to a JSON file. Returns the file path."""
    os.makedirs(settings.storage_state_dir, exist_ok=True)
    path = os.path.join(settings.storage_state_dir, f"{backend_name}.json")
    with open(path, "w") as f:
        json.dump(state, f)
    return path


def load_storage_state_from_file(backend_name: str) -> Optional[dict]:
    """Load storage state dict from a JSON file. Returns None if not found."""
    path = os.path.join(settings.storage_state_dir, f"{backend_name}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)
