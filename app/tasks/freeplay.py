"""
arq task for the /freeplay endpoint.
"""

import logging
import traceback

from app.backends.registry import get_backend_automation
from app.core.utils import send_webhook
from app.db.repository import get_game_by_backend_name

logger = logging.getLogger(__name__)


async def freeplay_task(ctx, backend_name: str, username: str, amount: int, user_id: int, freeplay_id: int) -> dict:
    result = None
    try:
        automation = get_backend_automation(backend_name)
        game = await get_game_by_backend_name(backend_name)
        backend_creds = {"username": game.username, "password": game.password}
        result = await automation.run_freeplay(username=username, amount=amount, backend_creds=backend_creds)
        return result
    except PlaywrightTimeoutError as e:
        logger.exception("create_task failed with playwright timeout exception for %s", backend_name)
        result = {"status": "error", "action": "create", "backend_name": backend_name, "error": str(e), "traceback": traceback.format_exc(), "message": f"{backend_name} backend was unresponsive. Please try again later"}
        return result
    except Exception as e:
        logger.exception("freeplay_task failed for %s", backend_name)
        result = {"status": "error", "action": "freeplay", "backend_name": backend_name , "error": str(e), "traceback": traceback.format_exc()}
        return result
    finally:
        result["user_id"] = user_id
        result["backend_id"] = game.id
        result["freeplay_id"] = freeplay_id
        await send_webhook(payload=result)