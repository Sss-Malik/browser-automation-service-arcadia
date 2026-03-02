"""
OrionStars helper utilities.

Common helper functions used across the OrionStars automation module.
"""

from playwright.async_api import Page

from app.backends.orionstars import config


async def wait_for_success_toast(page: Page, timeout: int = 5000) -> bool:
    """Wait for a success notification toast to appear."""
    try:
        await page.wait_for_selector(config.SELECTORS["success_toast"], timeout=timeout)
        return True
    except Exception:
        return False


async def wait_for_error_toast(page: Page, timeout: int = 5000) -> str | None:
    """Wait for an error toast and return its text, or None if none appears."""
    try:
        el = await page.wait_for_selector(config.SELECTORS["error_toast"], timeout=timeout)
        return await el.inner_text()
    except Exception:
        return None


async def search_user(page: Page, username: str) -> None:
    """Search for a user in the backend's search field."""
    await page.fill(config.SELECTORS["search_user_input"], username)
    # TODO: May need to press Enter or click a search button
    await page.keyboard.press("Enter")
    # TODO: Wait for results to load
