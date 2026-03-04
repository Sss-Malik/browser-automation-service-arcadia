"""
arq task for the /create endpoint.
Backend-agnostic: dispatches to the correct backend automation module.
"""

from app.backends.registry import get_backend_automation


async def read_task(ctx, backend_name: str, username: str) -> dict:
    automation = get_backend_automation(backend_name)
    return await automation.run_read(username=username)
