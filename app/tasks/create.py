"""
Celery task for the /create endpoint.
Backend-agnostic: dispatches to the correct backend automation module.
"""

import asyncio
from app.core.celery_app import celery_app
from app.backends.registry import get_backend_automation


@celery_app.task(name="app.tasks.create.create_task", bind=True)
def create_task(self, backend_name: str, number_of_accounts: int) -> dict:
    """
    Create accounts on the specified backend.

    Args:
        backend_name: Which backend to target.
        number_of_accounts: How many accounts to create.

    Returns:
        dict with results from the automation.
    """
    automation = get_backend_automation(backend_name)
    result = asyncio.run(
        automation.run_create(number_of_accounts=number_of_accounts)
    )
    return result
