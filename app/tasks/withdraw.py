"""
arq task for the /withdraw endpoint.
"""

from app.backends.registry import get_backend_automation


async def withdraw_task(ctx, backend_name: str, username: str, amount: int) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_withdraw(username=username, amount=amount)
