#!/usr/bin/env python3
"""Configuration loading from config.json."""

import json
from pathlib import Path
from typing import Any


def load_config(input_dir: str) -> dict[str, Any]:
    """Load and return the configuration from config.json.

    Args:
        input_dir: Path to the input directory containing config.json.

    Returns:
        Dictionary with configuration values.

    Raises:
        FileNotFoundError: If config.json is not found (required file).
    """
    config_path = Path(input_dir) / "config.json"
    if not config_path.exists():
        raise FileNotFoundError(f"Required file config.json not found in {input_dir}")
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)
