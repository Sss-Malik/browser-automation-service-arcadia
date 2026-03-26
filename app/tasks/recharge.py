"""
arq task for the /recharge endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.db.repository import get_game_by_backend_name, get_game_recharge_txn
from app.core.utils import send_webhook

from playwright.async_api import TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)


async def recharge_task(ctx, backend_name: str, username: str, user_id: int,  amount: int, transaction_id: str) -> dict:
    result = {
        "action": "recharge",
        "backend_name": backend_name,
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "error",
        "message": "",
        "user_id": user_id,
        "backend_id": None,
        "transaction_id": transaction_id,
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

        game_recharge_txn = await get_game_recharge_txn(transaction_id)
        if not game_recharge_txn or game_recharge_txn.status != "pending":
            result["message"] = "Game recharge txn not found or already claimed"
            return result




        backend_creds = {
            "username": game.username,
            "password": game.password,
        }

        task_result = await automation.run_recharge(
            username=username,
            amount=amount,
            backend_creds=backend_creds,
        )

        result.update({
            "status": task_result.get("status", "failed"),
            "message": task_result.get("message", ""),
            "previous_balance": task_result.get("previous_balance"),
            "new_balance": task_result.get("new_balance"),
        })

        return result
    except PlaywrightTimeoutError as e:
        logger.exception("recharge_task timeout for %s", backend_name)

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
        # ✅ Always safe now
        await send_webhook(payload=result)
