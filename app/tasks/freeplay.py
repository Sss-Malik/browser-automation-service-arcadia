"""
arq task for the /freeplay endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.core.utils import send_webhook
from app.db.repository import get_game_by_backend_name, get_freeplay
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)


async def freeplay_task(
        ctx,
        backend_name: str,
        username: str,
        amount: int,
        user_id: int,
        freeplay_id: int,
) -> dict:
    # ✅ Base response (single source of truth)
    result = {
        "action": "freeplay",
        "backend_name": backend_name,
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "error",
        "message": "",
        "user_id": user_id,
        "backend_id": None,
        "freeplay_id": freeplay_id,
        "error": None,
        "traceback": None,
    }

    try:
        automation = get_backend_automation(backend_name)

        game = await get_game_by_backend_name(backend_name)
        if not game:
            result["message"] = "Game backend not found"
            return result

        result["backend_id"] = game.id

        freeplay = await get_freeplay(freeplay_id)
        if not freeplay or freeplay.status != "in-progress":
            result["message"] = "Freeplay invalid or already claimed"
            return result

        backend_creds = {
            "username": game.username,
            "password": game.password,
        }

        # ✅ Execute automation
        task_result = await automation.run_freeplay(
            username=username,
            amount=amount,
            backend_creds=backend_creds,
        )

        # ✅ Merge results safely
        result.update({
            "status": task_result.get("status", "failed"),
            "message": task_result.get("message", ""),
            "previous_balance": task_result.get("previous_balance"),
            "new_balance": task_result.get("new_balance"),
        })

        return result

    except PlaywrightTimeoutError as e:
        logger.exception("freeplay_task timeout for %s", backend_name)

        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": f"{backend_name} backend was unresponsive. Please try again later",
        })
        return result

    except Exception as e:
        logger.exception("freeplay_task failed for %s", backend_name)

        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": "Something went wrong. Please try again later",
        })
        return result

    finally:
        # ✅ Always safe now
        await send_webhook(payload=result)