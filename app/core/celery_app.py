"""
Celery application instance.

Each backend gets its own queue so workers can consume tasks for a single
backend with --concurrency=1, guaranteeing sequential execution per platform.

Start a backend-specific worker:
    celery -A app.core.celery_app worker -Q gameroom --concurrency=1 --pool=solo

Start a worker that handles ALL backends:
    celery -A app.core.celery_app worker -Q gameroom,orionstars,juwa,... --pool=solo

NOTE: --pool=solo is required because Playwright needs to run in the main
thread (or use async).
"""

from celery import Celery
from kombu import Queue
from app.core.config import settings

celery_app = Celery(
    "browser_automation",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# One queue per supported backend
task_queues = [Queue(name) for name in settings.supported_backends]

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    result_expires=3600,
    task_queues=task_queues,
    task_default_queue=settings.supported_backends[0],
    broker_connection_retry_on_startup = False
)

# Explicitly import every task module so the @celery_app.task decorators
# register them. autodiscover_tasks looks for a single `tasks.py` per
# package, which doesn't match our one-file-per-task layout.
import app.tasks.create  # noqa: F401
import app.tasks.recharge  # noqa: F401
import app.tasks.withdraw  # noqa: F401
import app.tasks.reset_password  # noqa: F401
import app.tasks.freeplay  # noqa: F401
