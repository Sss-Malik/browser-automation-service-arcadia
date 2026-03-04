"""
PandaMaster helper utilities.
"""

from playwright.async_api import Page
from app.backends.pandamaster import config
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

def generate_credentials():
        def random_number_str(max_len):
            max_num_len = max_len - (len("user_") + len("PM"))
            return "".join(
                random.choices(string.digits, k=random.randint(1, max_num_len))
            )

        def generate_password():
            # randomly choose a word length range 4–6 letters
            filtered_words = [w for w in settings.words_for_password if 4 <= len(w) <= 6]

            # pick one random word
            word = random.choice(filtered_words)

            # append a random 1–3 digit number
            number = str(random.randint(1, 999))

            # combine them
            return f"{word}{number}"

        number_part = random_number_str(13)
        account_id = f"user_PM{number_part}"
        password = generate_password()
        return account_id, password