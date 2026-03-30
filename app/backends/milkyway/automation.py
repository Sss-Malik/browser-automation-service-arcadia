"""
MilkyWay automation orchestrator.
"""

from app.core.browser import BrowserManager
from app.backends.milkyway import config, login, actions, storage


async def _ensure_logged_in(page, backend_creds) -> None:
    await page.goto(config.DASHBOARD_URL)
    if await login.is_login_required(page):
        await login.perform_login(page, backend_creds)
        await storage.save_storage_state(page.context)


async def run_create(number_of_accounts: int, full_name: str, backend_creds: dict) -> dict:
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.create(page, number_of_accounts, full_name)
        return result


async def run_recharge(username: str, amount: int, backend_creds: dict) -> dict:
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        return await actions.recharge(page, username, amount)


async def run_withdraw(username: str, amount: int, backend_creds: dict) -> dict:
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        return await actions.withdraw(page, username, amount)


async def run_reset_password(username: str, backend_creds: dict) -> dict:
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        return await actions.reset_password(page, username)


async def run_freeplay(username: str, amount: int, backend_creds: dict) -> dict:
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()
    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        return await actions.freeplay(page, username, amount)


async def run_read(username: str, backend_creds: dict) -> dict:
    """Orchestrate the freeplay flow."""
    browser_mgr = await BrowserManager.get_instance()
    saved_state = storage.load_storage_state()

    async with browser_mgr.new_context(storage_state=saved_state) as context:
        page = await context.new_page()
        await _ensure_logged_in(page, backend_creds)
        result = await actions.read(page, username)
        return result