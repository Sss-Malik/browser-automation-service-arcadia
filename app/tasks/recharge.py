"""
arq task for the /recharge endpoint.
"""

from app.backends.registry import get_backend_automation


async def recharge_task(ctx, backend_name: str, username: str, amount: float) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_recharge(username=username, amount=amount)
