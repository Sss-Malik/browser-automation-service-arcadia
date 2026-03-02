"""
PandaMaster storage-state save/restore logic.
"""

import json
import os
from typing import Optional
from playwright.async_api import BrowserContext
from app.core.config import settings

BACKEND_NAME = "pandamaster"


def _state_path() -> str:
    os.makedirs(settings.storage_state_dir, exist_ok=True)
    return os.path.join(settings.storage_state_dir, f"{BACKEND_NAME}.json")


async def save_storage_state(context: BrowserContext) -> str:
    path = _state_path()
    state = await context.storage_state()
    with open(path, "w") as f:
        json.dump(state, f)
    return path


def load_storage_state() -> Optional[dict]:
    path = _state_path()
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)
