"""
OrionStars helper utilities.

Common helper functions used across the OrionStars automation module.
"""

from playwright.async_api import Page

from app.backends.orionstars import config
import random
import string
import re
from app.core.config import settings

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


def generate_credentials(full_name: str):

    def generate_account_id():
        max_len = 13

        # Convert name -> username format
        base_name = full_name.strip().replace(" ", "_")

        # Remove characters that are not letters, numbers, or underscore
        base_name = re.sub(r"[^A-Za-z0-9_]", "", base_name)

        # Ensure we always have something usable
        if not base_name:
            base_name = "user"

        # Generate random digits (1–3)
        number_len = random.randint(1, 3)
        numbers = "".join(random.choices(string.digits, k=number_len))

        # Trim base name so total length <= 13
        allowed_base_len = max_len - number_len
        base_name = base_name[:allowed_base_len]

        return f"{base_name}{numbers}"

    def generate_password():
        filtered_words = [w for w in settings.words_for_password if 4 <= len(w) <= 6]
        word = random.choice(filtered_words)
        number = str(random.randint(1, 999))
        return f"{word}{number}"

    account_id = generate_account_id()
    password = generate_password()

    return account_id, password