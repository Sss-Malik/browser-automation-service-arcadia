"""
Celery task for the /reset-password endpoint.
"""

import asyncio
from app.core.celery_app import celery_app
from app.backends.registry import get_backend_automation


@celery_app.task(name="tasks.reset_password", bind=True)
def reset_password_task(self, backend_name: str, username: str) -> dict:
    automation = get_backend_automation(backend_name)
    result = asyncio.run(
        automation.run_reset_password(username=username)
    )
    return result
