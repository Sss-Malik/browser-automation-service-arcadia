"""
arq worker settings.

Sequential workers (max_jobs=1): gameroom, vblink, ultrapanda
Concurrent workers (max_jobs=3): all other backends

Start a worker:
    ARQ_QUEUE=gameroom arq app.core.worker.SequentialWorkerSettings
    ARQ_QUEUE=orionstars arq app.core.worker.ConcurrentWorkerSettings
"""

import os

from arq.connections import RedisSettings

from app.core.config import settings
from app.tasks.create import create_task
from app.tasks.recharge import recharge_task
from app.tasks.withdraw import withdraw_task
from app.tasks.reset_password import reset_password_task
from app.tasks.freeplay import freeplay_task
from app.tasks.read import read_task


def _redis_settings() -> RedisSettings:
    return RedisSettings.from_dsn(settings.redis_url)


_functions = [
    create_task,
    recharge_task,
    withdraw_task,
    reset_password_task,
    freeplay_task,
    read_task,
]


class SequentialWorkerSettings:
    """For backends that require one task at a time (gameroom, vblink, ultrapanda)."""

    functions = _functions
    redis_settings = _redis_settings()
    queue_name = os.environ.get("ARQ_QUEUE", "default")
    max_jobs = 1
    job_timeout = 300
    keep_result = 3600


class ConcurrentWorkerSettings:
    """For backends that can handle parallel tasks."""

    functions = _functions
    redis_settings = _redis_settings()
    queue_name = os.environ.get("ARQ_QUEUE", "default")
    max_jobs = 3
    job_timeout = 300
    keep_result = 3600
