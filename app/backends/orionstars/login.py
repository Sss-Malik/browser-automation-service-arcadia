"""
OrionStars login detection and execution.
"""

from playwright.async_api import Page

from app.backends.orionstars import config


async def is_login_required(page: Page) -> bool:
    """
    Detect whether the current page is showing a login form.

    Returns:
        True if login is needed, False if already authenticated.
    """
    # TODO: Implement real detection logic
    login_form = await page.query_selector(config.SELECTORS["login_form"])
    return login_form is not None


async def perform_login(page: Page) -> None:
    """
    Execute the login flow using admin credentials from config.

    Steps:
        1. Navigate to login URL
        2. Fill username and password
        3. Click submit
        4. Wait for dashboard to load

    Raises:
        Exception: If login fails (timeout, wrong credentials, etc.)
    """
    await page.goto(config.LOGIN_URL)

    # Fill credentials
    await page.fill(config.SELECTORS["username_input"], config.ADMIN_USERNAME)
    await page.fill(config.SELECTORS["password_input"], config.ADMIN_PASSWORD)

    # Submit
    await page.click(config.SELECTORS["login_button"])

    # Wait for navigation to dashboard
    await page.wait_for_selector(
        config.SELECTORS["dashboard_indicator"], timeout=15000
    )
