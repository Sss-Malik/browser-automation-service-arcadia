"""
OrionStars storage-state save/restore logic.

Saves and restores browser context storage state (cookies + localStorage)
as JSON files. This avoids re-login on subsequent runs.
"""

import json
import os
from typing import Optional

from playwright.async_api import BrowserContext

from app.core.config import settings

BACKEND_NAME = "orionstars"


def _state_path() -> str:
    """Return the file path for this backend's storage state."""
    os.makedirs(settings.storage_state_dir, exist_ok=True)
    return os.path.join(settings.storage_state_dir, f"{BACKEND_NAME}.json")


async def save_storage_state(context: BrowserContext) -> str:
    """
    Save the current context's storage state to disk.

    Returns:
        The file path where the state was saved.
    """
    path = _state_path()
    state = await context.storage_state()
    with open(path, "w") as f:
        json.dump(state, f)
    return path


def load_storage_state() -> Optional[dict]:
    """
    Load a previously saved storage state from disk.

    Returns:
        dict suitable for passing to browser.new_context(storage_state=...),
        or None if no saved state exists.
    """
    path = _state_path()
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)
