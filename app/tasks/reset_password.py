"""
arq task for the /reset-password endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation

logger = logging.getLogger(__name__)


async def reset_password_task(ctx, backend_name: str, username: str) -> dict:
    try:
        automation = get_backend_automation(backend_name)
        return await automation.run_reset_password(username=username)
    except Exception as e:
        logger.exception("reset_password_task failed for %s", backend_name)
        return {"status": "error", "action": "reset_password", "backend": backend_name, "error": str(e), "traceback": traceback.format_exc()}
