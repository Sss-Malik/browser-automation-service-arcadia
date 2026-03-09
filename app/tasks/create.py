"""
arq task for the /create endpoint.
Backend-agnostic: dispatches to the correct backend automation module.
"""

from app.backends.registry import get_backend_automation


async def create_task(ctx, backend_name: str, number_of_accounts: int, full_name: str) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_create(number_of_accounts=number_of_accounts, full_name=full_name)
