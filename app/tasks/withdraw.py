"""
arq task for the /withdraw endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation

logger = logging.getLogger(__name__)


async def withdraw_task(ctx, backend_name: str, username: str, amount: int) -> dict:
    try:
        automation = get_backend_automation(backend_name)
        return await automation.run_withdraw(username=username, amount=amount)
    except Exception as e:
        logger.exception("withdraw_task failed for %s", backend_name)
        return {"status": "error", "action": "withdraw", "backend": backend_name, "error": str(e), "traceback": traceback.format_exc()}
