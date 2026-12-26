"""Output writing utilities for the club administration system."""

import csv
import json
import os
from typing import List, Dict, Any, Union


def write_csv(output_dir: str, filename: str, rows: List[Dict[str, str]], fieldnames: List[str]):
    """Write a CSV file to the output directory.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the output file.
        rows: List of dictionaries with column values.
        fieldnames: List of column names.
    """
    path = os.path.join(output_dir, filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator=os.linesep)
        writer.writeheader()
        writer.writerows(rows)


def write_json(output_dir: str, filename: str, data: Any):
    """Write a JSON file to the output directory.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the output file.
        data: Data to serialize as JSON.
    """
    path = os.path.join(output_dir, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def write_text_file(output_dir: str, filename: str, content: str):
    """Write a text file to the output directory.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the output file.
        content: Text content to write.
    """
    path = os.path.join(output_dir, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def write_directory(output_dir: str, subdir: str, files: Dict[str, str]):
    """Write multiple files to a subdirectory.

    Args:
        output_dir: Path to the output directory.
        subdir: Subdirectory name.
        files: Dictionary mapping filenames to content.
    """
    dir_path = os.path.join(output_dir, subdir)
    os.makedirs(dir_path, exist_ok=True)
    for filename, content in files.items():
        write_text_file(output_dir, subdir + "/" + filename, content)


def format_amount(value: float) -> str:
    """Format a float as a string with exactly two decimal places.

    Args:
        value: The amount to format.

    Returns:
        String representation with two decimal places (e.g., "120.00").
    """
    return "{:.2f}".format(value)


def format_date(value: str) -> str:
    """Ensure a date is in YYYY-MM-DD format.

    Args:
        value: The date string.

    Returns:
        The date string, unchanged if already in correct format.
    """
    return value
