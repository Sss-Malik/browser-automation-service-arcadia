"""
Celery task for the /recharge endpoint.
"""

import asyncio
from app.core.celery_app import celery_app
from app.backends.registry import get_backend_automation


@celery_app.task(name="tasks.recharge", bind=True)
def recharge_task(self, backend_name: str, username: str, amount: float) -> dict:
    automation = get_backend_automation(backend_name)
    result = asyncio.run(
        automation.run_recharge(username=username, amount=amount)
    )
    return result
