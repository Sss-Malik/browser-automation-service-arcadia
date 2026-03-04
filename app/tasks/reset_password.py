"""
arq task for the /reset-password endpoint.
"""

from app.backends.registry import get_backend_automation


async def reset_password_task(ctx, backend_name: str, username: str) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_reset_password(username=username)
