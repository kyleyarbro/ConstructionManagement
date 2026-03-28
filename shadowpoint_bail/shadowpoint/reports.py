"""CSV reporting utilities for active bonds and recovery cases."""

from __future__ import annotations

import csv
from pathlib import Path

from .db import get_connection


def ensure_reports_dir() -> Path:
    """Create reports directory and return path."""
    project_root = Path(__file__).resolve().parents[1]
    reports_dir = project_root / "exports"
    reports_dir.mkdir(exist_ok=True)
    return reports_dir


def export_query_to_csv(query: str, output_filename: str, params: tuple = ()) -> Path:
    """Execute query and export all rows to a CSV file."""
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    output_path = ensure_reports_dir() / output_filename
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if rows:
            writer.writerow(rows[0].keys())
            for row in rows:
                writer.writerow([row[k] for k in row.keys()])
        else:
            writer.writerow(["message"])
            writer.writerow(["No records found"])

    return output_path


def export_all_active_bonds() -> Path:
    """Export all active bonds summary to CSV."""
    return export_query_to_csv(
        """
        SELECT id, defendant_full_name, county, bond_amount, premium, amount_paid,
               (premium - amount_paid) AS balance_due,
               court_date, status
        FROM active_bonds
        ORDER BY court_date ASC
        """,
        "active_bonds_summary.csv",
    )


def export_all_recovery_cases() -> Path:
    """Export all recovery case summary to CSV."""
    return export_query_to_csv(
        """
        SELECT id, bond_id, defendant_full_name, county, recovery_status,
               last_known_address, vehicle, risk_notes
        FROM recovery_cases
        ORDER BY created_at DESC
        """,
        "recovery_cases_summary.csv",
    )


def export_upcoming_court_dates(days_ahead: int = 30) -> Path:
    """Export upcoming court dates within a future window."""
    return export_query_to_csv(
        """
        SELECT id, defendant_full_name, county, court_date, status
        FROM active_bonds
        WHERE date(court_date) BETWEEN date('now') AND date('now', '+' || ? || ' day')
        ORDER BY court_date ASC
        """,
        "upcoming_court_dates.csv",
        (days_ahead,),
    )


def export_open_balances() -> Path:
    """Export bonds that still have unpaid premium balance."""
    return export_query_to_csv(
        """
        SELECT id, defendant_full_name, premium, amount_paid,
               (premium - amount_paid) AS balance_due,
               indemnitor_name, indemnitor_phone, status
        FROM active_bonds
        WHERE (premium - amount_paid) > 0
        ORDER BY balance_due DESC
        """,
        "open_balances.csv",
    )
