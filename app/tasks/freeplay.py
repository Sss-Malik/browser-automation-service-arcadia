"""
Celery task for the /freeplay endpoint.
"""

import asyncio
from app.core.celery_app import celery_app
from app.backends.registry import get_backend_automation


@celery_app.task(name="tasks.freeplay", bind=True)
def freeplay_task(self, backend_name: str, username: str, amount: float) -> dict:
    automation = get_backend_automation(backend_name)
    result = asyncio.run(
        automation.run_freeplay(username=username, amount=amount)
    )
    return result
