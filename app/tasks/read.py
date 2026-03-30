"""
arq task for the /read endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.core.utils import send_webhook
from app.db.repository import get_game_by_backend_name, get_game_read
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)


async def read_task(ctx, backend_name: str, username: str, user_id: int, read_id: int) -> dict:
    result = {
        "action": "read",
        "backend_name": "milkyway",
        "user_name": username,
        "user_data": None,
        "status": "error",
        "user_id": user_id,
        "backend_id": None,
        "read_id": read_id,
        "message": ""
    }
    try:
        automation = get_backend_automation(backend_name)
        game = await get_game_by_backend_name(backend_name)

        if not game:
            result["message"] = "Game backend not found"
            return result

        result["backend_id"] = game.id

        game_read = await get_game_read(read_id)
        if not game_read or game_read.status != "pending":
            result["message"] = "Game read not found or already completed"
            return result


        backend_creds = {"username": game.username, "password": game.password}

        task_result = await automation.run_read(username=username, backend_creds=backend_creds)
        result.update({
            "status": task_result.get("status", "failed"),
            "message": task_result.get("message", ""),
            "user_data": task_result.get("user_data", None),
        })

        return result


    except PlaywrightTimeoutError as e:
        logger.exception("read_task timeout for %s", backend_name)
        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": f"{backend_name} backend was unresponsive. Please try again later",
        })
        return result

    except Exception as e:
        logger.exception("recharge_task failed for %s", backend_name)

        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": "Something went wrong. Please try again later",
        })
        return result

    finally:
        await send_webhook(result)
