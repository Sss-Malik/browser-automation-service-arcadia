"""
arq task for the /reset-password endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.db.repository import get_game_by_backend_name, get_game_reset_password
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from app.core.utils import send_webhook

logger = logging.getLogger(__name__)


async def reset_password_task(ctx, backend_name: str, username: str, user_id: int, reset_password_id: int) -> dict:
    result = {
        "action": "reset_password",
        "backend_name": backend_name,
        "user_name": username,
        "new_password": None,
        "status": "error",
        "backend_id": None,
        "message": "",
        "reset_password_id": reset_password_id,
        "user_id": user_id,
    }
    try:
        automation = get_backend_automation(backend_name)
        game = await get_game_by_backend_name(backend_name)

        if not game:
            result['message'] = "Game backend not found"
            return result

        result["backend_id"] = game.id

        game_reset_pw = await get_game_reset_password(reset_password_id)

        if not game_reset_pw or game_reset_pw.status != "pending":
            result['message'] = "Game reset password not found or already processed"
            return result

        backend_creds = {"username": game.username, "password": game.password}

        task_result = await automation.run_reset_password(username=username, backend_creds=backend_creds)
        result.update({
            "status": task_result.get("status", "failed"),
            "message": task_result.get("message", ""),
            "new_password": task_result.get("new_password", None),
        })

        return result
    except PlaywrightTimeoutError as e:
        logger.exception("reset_password_task timeout for %s", backend_name)
        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": f"{backend_name} backend was unresponsive. Please try again later",
        })
        return result

    except Exception as e:
        logger.exception("reset_password_task failed for %s", backend_name)

        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": "Something went wrong. Please try again later",
        })
        return result

    finally:
        await send_webhook(result)
