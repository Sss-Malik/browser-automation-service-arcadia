"""
arq task for the /create endpoint.
Backend-agnostic: dispatches to the correct backend automation module.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.db.repository import get_game_by_backend_name
from app.core.utils import send_webhook
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)


async def create_task(ctx, backend_name: str, number_of_accounts: int, full_name: str, user_id: int) -> dict:
    result = None
    try:
        automation = get_backend_automation(backend_name)
        game = await get_game_by_backend_name(backend_name)
        backend_creds = {"username": game.username, "password": game.password}
        result = await automation.run_create(number_of_accounts=number_of_accounts, full_name=full_name, backend_creds=backend_creds)
        return result
    except PlaywrightTimeoutError as e:
        logger.exception("create_task failed with playwright timeout exception for %s", backend_name)
        result = {"status": "error", "action": "create", "backend_name": backend_name, "error": str(e), "traceback": traceback.format_exc(), "message": f"{backend_name} backend was unresponsive. Please try again later"}
        return result
    except Exception as e:
        logger.exception("create_task failed with critical exception for %s", backend_name)
        result = {"status": "error", "action": "create", "backend_name": backend_name, "error": str(e), "traceback": traceback.format_exc(), "message": "Something went wrong. Please try again later"}
        return result
    finally:
        result["user_id"] = user_id
        result["backend_id"] = game.id
        await send_webhook(payload=result)
