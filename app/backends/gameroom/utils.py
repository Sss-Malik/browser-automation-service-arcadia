"""
GameRoom helper utilities.
"""

from playwright.async_api import Page
from app.backends.gameroom import config
import random
import string
from app.core.config import settings



async def wait_for_success_toast(page: Page, timeout: int = 5000) -> bool:
    try:
        await page.wait_for_selector(config.SELECTORS["success_toast"], timeout=timeout)
        return True
    except Exception:
        return False


async def search_user(page: Page, username: str) -> None:
    await page.fill(config.SELECTORS["search_user_input"], username)
    await page.keyboard.press("Enter")


def generate_credentials(use_special_char=False):
    # Generate account_id
    prefix = "user"
    BACKEND_SIGNATURE = "GR"
    max_total_length = 13

    def generate_account_id():
        while True:
            word = random.choice(settings.words_for_username)
            # calculate remaining length for digits
            base = f"{prefix}{BACKEND_SIGNATURE}{word}"
            remaining_length = max_total_length - len(base)

            if remaining_length <= 0:
                continue

            number_length = random.randint(1, remaining_length)

            random_number = ''.join(
                random.choices(string.digits, k=number_length)
            )

            idx = f"{base}{random_number}"

            # ensure letters + digits exist
            if any(c.isdigit() for c in idx) and any(c.isalpha() for c in idx):
                return idx

    account_id = generate_account_id()

    def generate_password():
        # randomly choose a word length range 4–6 letters
        filtered_words = [w for w in settings.words_for_password if 4 <= len(w) <= 6]

        # pick one random word
        word = random.choice(filtered_words)

        # append a random 1–3 digit number
        number = str(random.randint(1, 999))

        # combine them
        result = f"{word}{number}".capitalize()
        if use_special_char:
            result += "@"
        return result
    password = generate_password()

    return account_id, password
