"""
Celery application instance.

Start worker with:
    celery -A app.core.celery_app worker --loglevel=info --pool=solo

NOTE: --pool=solo is required because Playwright needs to run in the main
thread (or use async). For production, consider using --pool=threads or
a custom async executor.
"""

from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "browser_automation",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    result_expires=3600,  # results expire after 1 hour
)

# Auto-discover tasks from the tasks package
celery_app.autodiscover_tasks(["app.tasks"])
