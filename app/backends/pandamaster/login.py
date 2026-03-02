"""
PandaMaster login detection and execution.
"""

from playwright.async_api import Page
from app.backends.pandamaster import config


async def is_login_required(page: Page) -> bool:
    login_form = await page.query_selector(config.SELECTORS["login_form"])
    return login_form is not None


async def perform_login(page: Page) -> None:
    await page.goto(config.LOGIN_URL)
    await page.fill(config.SELECTORS["username_input"], config.ADMIN_USERNAME)
    await page.fill(config.SELECTORS["password_input"], config.ADMIN_PASSWORD)
    await page.click(config.SELECTORS["login_button"])
    await page.wait_for_selector(config.SELECTORS["dashboard_indicator"], timeout=15000)
