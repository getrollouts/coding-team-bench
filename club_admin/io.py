#!/usr/bin/env python3
"""Input/output utilities for the club administration system.

Handles reading CSV files, writing CSV/JSON/XML outputs,
and discovering input files.
"""

import csv
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd


# ---------------------------------------------------------------------------
# Reading input files
# ---------------------------------------------------------------------------

def read_csv_file(path: str) -> pd.DataFrame:
    """Read a CSV file into a pandas DataFrame.

    Args:
        path: Path to the CSV file.

    Returns:
        DataFrame with the CSV data.
    """
    if not os.path.exists(path):
        return pd.DataFrame()
    try:
        return pd.read_csv(path, dtype=str)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def read_json_file(path: str) -> dict[str, Any]:
    """Read a JSON file.

    Args:
        path: Path to the JSON file.

    Returns:
        Parsed JSON as a dictionary.
    """
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def discover_files(input_dir: str, pattern: str) -> list[str]:
    """Discover files matching a glob pattern in the input directory.

    Args:
        input_dir: The input directory to search.
        pattern: Glob pattern (e.g., 'bank_*.csv').

    Returns:
        Sorted list of matching file paths (relative to input_dir).
    """
    dir_path = Path(input_dir)
    if not dir_path.exists():
        return []
    return sorted(str(p) for p in dir_path.glob(pattern))


# ---------------------------------------------------------------------------
# Writing output files
# ---------------------------------------------------------------------------

def write_csv_file(output_dir: str, filename: str, data: pd.DataFrame) -> None:
    """Write a DataFrame to a CSV file.

    Args:
        output_dir: The output directory.
        filename: Name of the output file.
        data: DataFrame to write.
    """
    out_path = os.path.join(output_dir, filename)
    os.makedirs(output_dir, exist_ok=True)
    if data is not None and len(data) > 0:
        data.to_csv(out_path, index=False, lineterminator='\n')
    else:
        # Write header only if DataFrame has columns
        if data is not None and len(data.columns) > 0:
            with open(out_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(data.columns.tolist())
        else:
            with open(out_path, 'w', encoding='utf-8', newline='') as f:
                f.write('')


def write_json_file(output_dir: str, filename: str, data: Any) -> None:
    """Write data as JSON to a file.

    Args:
        output_dir: The output directory.
        filename: Name of the output file.
        data: Data to serialize (must be JSON-serializable).
    """
    out_path = os.path.join(output_dir, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_text_file(output_dir: str, filename: str, content: str) -> None:
    """Write text content to a file.

    Args:
        output_dir: The output directory.
        filename: Name of the output file.
        content: Text content to write.
    """
    out_path = os.path.join(output_dir, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)


def write_xml_file(output_dir: str, filename: str, content: str) -> None:
    """Write XML content to a file.

    Args:
        output_dir: The output directory.
        filename: Name of the output file.
        content: XML string content.
    """
    out_path = os.path.join(output_dir, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)


def write_text_file_with_dir(output_dir: str, subdir: str, filename: str, content: str) -> None:
    """Write text content to a file in a subdirectory.

    Args:
        output_dir: The base output directory.
        subdir: Subdirectory name.
        filename: Name of the output file.
        content: Text content to write.
    """
    subdir_path = os.path.join(output_dir, subdir)
    os.makedirs(subdir_path, exist_ok=True)
    out_path = os.path.join(subdir_path, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)
