"""
arq task for the /freeplay endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation

logger = logging.getLogger(__name__)


async def freeplay_task(ctx, backend_name: str, username: str, amount: float) -> dict:
    try:
        automation = get_backend_automation(backend_name)
        return await automation.run_freeplay(username=username, amount=amount)
    except Exception as e:
        logger.exception("freeplay_task failed for %s", backend_name)
        return {"status": "error", "action": "freeplay", "backend": backend_name, "error": str(e), "traceback": traceback.format_exc()}
