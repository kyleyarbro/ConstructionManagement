"""Active bonds CRUD operations and CLI flows."""

from __future__ import annotations

from typing import Any

from .db import get_connection, touch_updated_at
from .utils import prompt_date, prompt_float, prompt_text, print_rows, row_to_dict_list

ACTIVE_BOND_FIELDS = [
    "defendant_full_name",
    "dob",
    "ssn_last_four",
    "phone",
    "address",
    "employer",
    "charges",
    "county",
    "bond_amount",
    "premium",
    "amount_paid",
    "indemnitor_name",
    "indemnitor_phone",
    "court_date",
    "status",
    "notes",
]


def add_bond_interactive() -> int:
    """Prompt user for new bond data and insert record."""
    print("\nAdd Active Bond")
    payload = {
        "defendant_full_name": prompt_text("Defendant full name"),
        "dob": prompt_date("DOB (YYYY-MM-DD)"),
        "ssn_last_four": prompt_text("SSN last four"),
        "phone": prompt_text("Phone"),
        "address": prompt_text("Address"),
        "employer": prompt_text("Employer", required=False),
        "charges": prompt_text("Charges"),
        "county": prompt_text("County"),
        "bond_amount": prompt_float("Bond amount"),
        "premium": prompt_float("Premium"),
        "amount_paid": prompt_float("Amount paid", required=False, default=0.0),
        "indemnitor_name": prompt_text("Indemnitor name"),
        "indemnitor_phone": prompt_text("Indemnitor phone"),
        "court_date": prompt_date("Court date (YYYY-MM-DD)"),
        "status": prompt_text("Status", default="active"),
        "notes": prompt_text("Notes", required=False),
    }
    return create_bond(payload)


def create_bond(data: dict[str, Any]) -> int:
    """Create an active bond and return inserted ID."""
    values = [data.get(field) for field in ACTIVE_BOND_FIELDS]
    placeholders = ", ".join(["?"] * len(ACTIVE_BOND_FIELDS))
    with get_connection() as conn:
        cur = conn.execute(
            f"""
            INSERT INTO active_bonds ({', '.join(ACTIVE_BOND_FIELDS)})
            VALUES ({placeholders})
            """,
            values,
        )
        return int(cur.lastrowid)


def list_bonds(search: str | None = None) -> list[dict[str, Any]]:
    """Return active bonds optionally filtered by name, county, or status."""
    query = "SELECT * FROM active_bonds"
    params: tuple[Any, ...] = ()
    if search:
        query += (
            " WHERE defendant_full_name LIKE ? OR county LIKE ? "
            "OR status LIKE ? OR charges LIKE ?"
        )
        token = f"%{search}%"
        params = (token, token, token, token)
    query += " ORDER BY court_date ASC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return row_to_dict_list(rows)


def print_bonds(search: str | None = None) -> None:
    """Display active bonds in terminal."""
    bonds = list_bonds(search=search)
    trimmed = [
        {
            "id": b["id"],
            "defendant": b["defendant_full_name"],
            "county": b["county"],
            "court_date": b["court_date"],
            "status": b["status"],
            "premium": b["premium"],
            "amount_paid": b["amount_paid"],
        }
        for b in bonds
    ]
    print_rows(trimmed)


def get_bond(bond_id: int) -> dict[str, Any] | None:
    """Fetch one active bond by ID."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM active_bonds WHERE id = ?", (bond_id,)).fetchone()
    return dict(row) if row else None


def update_bond_interactive(bond_id: int) -> bool:
    """Edit an active bond in an interactive prompt."""
    existing = get_bond(bond_id)
    if not existing:
        print("Bond not found.")
        return False

    print("\nEdit Active Bond (press Enter to keep current value)")
    updated = {
        "defendant_full_name": prompt_text("Defendant full name", default=existing["defendant_full_name"]),
        "dob": prompt_date("DOB (YYYY-MM-DD)", default=existing["dob"]),
        "ssn_last_four": prompt_text("SSN last four", default=existing["ssn_last_four"]),
        "phone": prompt_text("Phone", default=existing["phone"]),
        "address": prompt_text("Address", default=existing["address"]),
        "employer": prompt_text("Employer", required=False, default=existing["employer"] or ""),
        "charges": prompt_text("Charges", default=existing["charges"]),
        "county": prompt_text("County", default=existing["county"]),
        "bond_amount": prompt_float("Bond amount", default=existing["bond_amount"]),
        "premium": prompt_float("Premium", default=existing["premium"]),
        "amount_paid": prompt_float("Amount paid", default=existing["amount_paid"]),
        "indemnitor_name": prompt_text("Indemnitor name", default=existing["indemnitor_name"]),
        "indemnitor_phone": prompt_text("Indemnitor phone", default=existing["indemnitor_phone"]),
        "court_date": prompt_date("Court date (YYYY-MM-DD)", default=existing["court_date"]),
        "status": prompt_text("Status", default=existing["status"]),
        "notes": prompt_text("Notes", required=False, default=existing["notes"] or ""),
    }
    return update_bond(bond_id, updated)


def update_bond(bond_id: int, data: dict[str, Any]) -> bool:
    """Update an active bond record."""
    assignments = ", ".join([f"{field} = ?" for field in ACTIVE_BOND_FIELDS])
    values = [data.get(field) for field in ACTIVE_BOND_FIELDS] + [bond_id]

    with get_connection() as conn:
        result = conn.execute(
            f"UPDATE active_bonds SET {assignments} WHERE id = ?",
            values,
        )
        if result.rowcount <= 0:
            return False
        touch_updated_at(conn, "active_bonds", bond_id)
        return True


def delete_bond(bond_id: int) -> bool:
    """Delete active bond by ID."""
    with get_connection() as conn:
        result = conn.execute("DELETE FROM active_bonds WHERE id = ?", (bond_id,))
    return result.rowcount > 0
