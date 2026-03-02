"""
PandaMaster helper utilities.
"""

from playwright.async_api import Page
from app.backends.pandamaster import config


async def wait_for_success_toast(page: Page, timeout: int = 5000) -> bool:
    try:
        await page.wait_for_selector(config.SELECTORS["success_toast"], timeout=timeout)
        return True
    except Exception:
        return False


async def search_user(page: Page, username: str) -> None:
    await page.fill(config.SELECTORS["search_user_input"], username)
    await page.keyboard.press("Enter")
