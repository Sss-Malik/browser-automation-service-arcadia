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


async def create_task(
    ctx,
    backend_name: str,
    number_of_accounts: int,
    full_name: str,
    user_id: int
) -> dict:

    # ✅ Unified base response
    result = {
        "action": "create",
        "backend_name": backend_name,
        "count": number_of_accounts,
        "status": "error",
        "account_created": [],
        "message": "",
        "user_id": user_id,
        "backend_id": None,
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

        backend_creds = {
            "username": game.username,
            "password": game.password,
        }

        # ✅ Run automation
        task_result = await automation.run_create(
            number_of_accounts=number_of_accounts,
            full_name=full_name,
            backend_creds=backend_creds,
        )

        # ✅ Merge automation result safely
        result.update({
            "status": task_result.get("status", "failed"),
            "message": task_result.get("message"),
            "account_created": task_result.get("account_created", []),
        })

        return result

    except PlaywrightTimeoutError as e:
        logger.exception(
            "create_task timeout for %s", backend_name
        )

        result.update({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc(),
            "message": f"{backend_name} backend was unresponsive. Please try again later",
        })
        return result

    except Exception as e:
        logger.exception(
            "create_task failed with critical exception for %s",
            backend_name
        )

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