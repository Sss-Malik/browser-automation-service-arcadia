"""
Backend registry.

Maps backend_name strings to their automation module.
This is the only place that needs to be updated when adding a new backend.
"""

import importlib
from typing import Any


def get_backend_automation(backend_name: str) -> Any:
    """
    Dynamically import and return the automation module for a given backend.

    Args:
        backend_name: e.g. "orionstars", "gameroom"

    Returns:
        The automation module (app.backends.<name>.automation)

    Raises:
        ImportError: if the backend module doesn't exist.
    """
    module_path = f"app.backends.{backend_name}.automation"
    module = importlib.import_module(module_path)
    return module
