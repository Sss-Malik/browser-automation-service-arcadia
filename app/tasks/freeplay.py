"""
arq task for the /freeplay endpoint.
"""

from app.backends.registry import get_backend_automation


async def freeplay_task(ctx, backend_name: str, username: str, amount: float) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_freeplay(username=username, amount=amount)
