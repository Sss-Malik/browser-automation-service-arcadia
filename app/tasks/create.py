"""
arq task for the /create endpoint.
Backend-agnostic: dispatches to the correct backend automation module.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation

logger = logging.getLogger(__name__)


async def create_task(ctx, backend_name: str, number_of_accounts: int, full_name: str) -> dict:
    try:
        automation = get_backend_automation(backend_name)
        return await automation.run_create(number_of_accounts=number_of_accounts, full_name=full_name)
    except Exception as e:
        logger.exception("create_task failed for %s", backend_name)
        return {"status": "error", "action": "create", "backend": backend_name, "error": str(e), "traceback": traceback.format_exc()}
