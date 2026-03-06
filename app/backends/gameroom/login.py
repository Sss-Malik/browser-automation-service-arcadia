"""
GameRoom login detection and execution.
"""

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
from app.backends.gameroom import config
from anticaptchaofficial.imagecaptcha import *
from app.core.config import settings
from pathlib import Path
import asyncio


async def is_login_required(page: Page) -> bool:
    """
    Detect whether the current page is showing a login form.

    Returns:
        True if login is needed, False if already authenticated.
    """
    if "login" in page.url:
        return True
    else:
        await page.reload(wait_until="networkidle")
        return False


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
    await page.goto(config.LOGIN_URL, wait_until="domcontentloaded")

    # Fill credentials
    await page.fill(config.SELECTORS["username_input"], config.ADMIN_USERNAME)
    await page.fill(config.SELECTORS["password_input"], config.ADMIN_PASSWORD)

    await page.wait_for_timeout(5000)

    for attempt in range(config.CAPTCHA_ATTEMPTS):
        captcha_text = None
        try:
            ts = int(time.time())
            img_path = Path(__file__).parent / "captcha" / f"captcha_{ts}.png"
            img_path.parent.mkdir(parents=True, exist_ok=True)
            await page.locator(config.SELECTORS["captcha_img_el"]).screenshot(type="png", path=str(img_path))
            print(f"Captcha screenshot saved to {img_path}")

            solver = imagecaptcha()

            solver.set_key(settings.anticaptcha_api_key)
            solver.set_numeric(1)

            captcha_text = await solve_captcha(solver=solver, img_path=img_path)

        except Exception as e:
            print(f"CAPTCHA exception: {e}")

        if not captcha_text:
            print("CAPTCHA solver returned empty result, retrying…")
            await page.reload(wait_until="domcontentloaded")
            continue

        await page.fill(config.SELECTORS["captcha_code_input"], captcha_text)

        await page.locator(config.SELECTORS["login_button"]).click()
        try:
            dialog_el = page.locator("div.layui-layer.layui-layer-dialog")
            await dialog_el.wait_for(timeout=5000, state="visible")
            text = (await dialog_el.inner_text()).strip().lower()
            if "the verification code is incorrect" in text:
                print("Incorrect CAPTCHA entered.")
                solver.report_incorrect_image_captcha()
                await page.reload(wait_until="domcontentloaded")
            elif "username or password error" in text:
                print("Incorrect login credentials.")
                raise Exception(f"Incorrect login credentials for backend: {config.LOGIN_URL}")

            elif "users login succeeded" in text:
                print("login successful")
                break
            else:
                print(f"Unknown dialog message: {text}")
                break
        except PlaywrightTimeoutError:
            print("Login likely successful (no error dialog detected).")
            break

    game_user = page.locator('a', has_text="Game User")
    await game_user.wait_for(state="visible", timeout=20_000)
    await game_user.click()
    user_mgmt = page.locator('a[data-url="/admin/player/index"]')
    await user_mgmt.wait_for(state="visible", timeout=20_000)
    await user_mgmt.click()


async def solve_captcha(solver, img_path):
    loop = asyncio.get_running_loop()
    try:
        return await loop.run_in_executor(
            None, solver.solve_and_return_solution, str(img_path)
        )
    except Exception as e:
        print(f"CAPTCHA solving error: {e}")
        return None
