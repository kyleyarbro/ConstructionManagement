"""Shared utility functions for CLI input and data formatting."""

from __future__ import annotations

from datetime import datetime
from typing import Any


DATE_FMT = "%Y-%m-%d"


def prompt_text(label: str, required: bool = True, default: str | None = None) -> str:
    """Prompt for text input with optional required/default behavior."""
    while True:
        suffix = f" [{default}]" if default else ""
        value = input(f"{label}{suffix}: ").strip()
        if value:
            return value
        if default is not None:
            return default
        if not required:
            return ""
        print("This field is required.")


def prompt_float(label: str, required: bool = True, default: float | None = None) -> float:
    """Prompt for numeric input and convert to float."""
    while True:
        suffix = f" [{default}]" if default is not None else ""
        raw = input(f"{label}{suffix}: ").strip()
        if not raw and default is not None:
            return float(default)
        if not raw and not required:
            return 0.0
        try:
            return float(raw)
        except ValueError:
            print("Enter a valid number.")


def prompt_date(label: str, required: bool = True, default: str | None = None) -> str:
    """Prompt for date input in YYYY-MM-DD format."""
    while True:
        value = prompt_text(label, required=required, default=default)
        if not value and not required:
            return ""
        try:
            datetime.strptime(value, DATE_FMT)
            return value
        except ValueError:
            print("Use date format YYYY-MM-DD.")


def print_rows(rows: list[dict[str, Any]]) -> None:
    """Print a simple table-like output for row dictionaries."""
    if not rows:
        print("No records found.")
        return

    columns = list(rows[0].keys())
    widths = {col: len(col) for col in columns}

    for row in rows:
        for col in columns:
            widths[col] = max(widths[col], len(str(row.get(col, ""))))

    header = " | ".join(col.ljust(widths[col]) for col in columns)
    separator = "-+-".join("-" * widths[col] for col in columns)

    print(header)
    print(separator)
    for row in rows:
        line = " | ".join(str(row.get(col, "")).ljust(widths[col]) for col in columns)
        print(line)


def row_to_dict_list(rows: list[Any]) -> list[dict[str, Any]]:
    """Convert sqlite3.Row results into plain dictionaries."""
    return [dict(r) for r in rows]
