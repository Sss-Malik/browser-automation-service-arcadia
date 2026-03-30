"""
OrionStars automation orchestrator.

This is the entry point that Celery tasks call. It handles:
1. Getting a browser context (with optional storage state restore)
2. Detecting and performing login if needed
3. Dispatching to the correct action
4. Saving storage state after login
5. Returning the result

Each `run_*` function follows the same pattern:
    context → page → ensure_logged_in → action → result
"""

from app.core.browser import BrowserManager
from app.backends.orionstars import config, login, actions, storage


async def _ensure_logged_in(page, backend_creds) -> None:
    """
    Navigate to the dashboard URL, detect if login is required,
    and perform login + save state if so.
    """
    await page.goto(config.DASHBOARD_URL, wait_until="domcontentloaded")

    if await login.is_login_required(page):
        await login.perform_login(page, backend_creds)
        # Save storage state so next run can skip login
        await storage.save_storage_state(page.context)


async def run_create(number_of_accounts: int, full_name: str, backend_creds: dict) -> dict:
    """Orchestrate the create-accounts flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    print(backend_creds)

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.create(page, number_of_accounts, full_name)
        return result


async def run_recharge(username: str, amount: int, backend_creds: dict) -> dict:
    """Orchestrate the recharge flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.recharge(page, username, amount)
        return result


async def run_withdraw(username: str, amount: int, backend_creds: dict) -> dict:
    """Orchestrate the withdraw flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.withdraw(page, username, amount)
        return result


async def run_reset_password(username: str, backend_creds: dict) -> dict:
    """Orchestrate the reset-password flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.reset_password(page, username)
        return result


async def run_freeplay(username: str, amount: float) -> dict:
    """Orchestrate the freeplay flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page)
        result = await actions.freeplay(page, username, amount)
        return result

async def run_read(username: str, backend_creds: dict) -> dict:
    """Orchestrate the freeplay flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.read(page, username)
        return result
