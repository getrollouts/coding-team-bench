"""Configuration loading."""
import json
import os
from clubadmin.data_types import Config


def load_config(input_dir: str) -> Config:
    """Load config.json from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        Config object with all configuration values.

    Raises:
        FileNotFoundError: If config.json is missing.
    """
    config_path = os.path.join(input_dir, "config.json")
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"config.json not found in {input_dir}")
    with open(config_path, encoding="utf-8") as f:
        data = json.load(f)
    return Config(
        year=data["year"],
        today=data["today"],
        fees=data["fees"],
        family_cap=data["family_cap"],
        due_date=data["due_date"],
        collection_date=data["collection_date"],
        creditor=data["creditor"],
        return_fee=data["return_fee"],
        reminder_fees=data["reminder_fees"],
    )
