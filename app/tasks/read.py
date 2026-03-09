"""
arq task for the /read endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation

logger = logging.getLogger(__name__)


async def read_task(ctx, backend_name: str, username: str) -> dict:
    try:
        automation = get_backend_automation(backend_name)
        return await automation.run_read(username=username)
    except Exception as e:
        logger.exception("read_task failed for %s", backend_name)
        return {"status": "error", "action": "read", "backend": backend_name, "error": str(e), "traceback": traceback.format_exc()}
