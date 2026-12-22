"""Generating reminder letters for members who owe money."""
from __future__ import annotations
from .models import MemberBalance

def generate_reminders(balances: dict[str, MemberBalance], output_dir: str) -> None:
    """Generate reminder letter .txt files in output_dir for members who owe money."""
    raise NotImplementedError
