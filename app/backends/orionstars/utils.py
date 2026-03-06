"""
OrionStars helper utilities.

Common helper functions used across the OrionStars automation module.
"""

from playwright.async_api import Page

from app.backends.orionstars import config
import random
import string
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


def generate_credentials():
    def generate_account_id():
        prefix = "user_OS"
        word = random.choice(settings.words_for_username)

        remaining_len = 13 - (len(prefix) + len(word))

        number_part = ""
        if remaining_len > 0:
            number_part = "".join(
                random.choices(string.digits, k=random.randint(1, remaining_len))
            )

        account_id = f"{prefix}{word}{number_part}"
        return account_id

    def generate_password():
        # randomly choose a word length range 4–6 letters
        filtered_words = [w for w in settings.words_for_password if 4 <= len(w) <= 6]

        # pick one random word
        word = random.choice(filtered_words)

        # append a random 1–3 digit number
        number = str(random.randint(1, 999))

        # combine them
        return f"{word}{number}"

    account_id = generate_account_id()
    password = generate_password()
    return account_id, password
