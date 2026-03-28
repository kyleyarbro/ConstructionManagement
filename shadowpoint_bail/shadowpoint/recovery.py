"""Recovery case operations and copy-from-bond behavior."""

from __future__ import annotations

from typing import Any

from .active_bonds import get_bond
from .db import get_connection, touch_updated_at
from .utils import prompt_text, print_rows, row_to_dict_list

RECOVERY_FIELDS = [
    "bond_id",
    "defendant_full_name",
    "dob",
    "ssn_last_four",
    "phone",
    "county",
    "bond_amount",
    "indemnitor_name",
    "indemnitor_phone",
    "last_known_address",
    "employer",
    "vehicle",
    "associates",
    "social_links",
    "recovery_status",
    "risk_notes",
    "notes",
]


def create_recovery_case(data: dict[str, Any]) -> int:
    """Create a new recovery case."""
    values = [data.get(field) for field in RECOVERY_FIELDS]
    placeholders = ", ".join(["?"] * len(RECOVERY_FIELDS))
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO recovery_cases ({', '.join(RECOVERY_FIELDS)}) VALUES ({placeholders})",
            values,
        )
        return int(cur.lastrowid)


def copy_bond_to_recovery(bond_id: int) -> int | None:
    """Copy core bond details into recovery module with one action."""
    bond = get_bond(bond_id)
    if not bond:
        return None

    payload = {
        "bond_id": bond["id"],
        "defendant_full_name": bond["defendant_full_name"],
        "dob": bond["dob"],
        "ssn_last_four": bond["ssn_last_four"],
        "phone": bond["phone"],
        "county": bond["county"],
        "bond_amount": bond["bond_amount"],
        "indemnitor_name": bond["indemnitor_name"],
        "indemnitor_phone": bond["indemnitor_phone"],
        "last_known_address": bond["address"],
        "employer": bond["employer"],
        "vehicle": "",
        "associates": "",
        "social_links": "",
        "recovery_status": "new",
        "risk_notes": f"Imported from active bond #{bond_id}",
        "notes": bond["notes"] or "",
    }
    return create_recovery_case(payload)


def add_recovery_case_interactive() -> int:
    """Manually add a recovery case through CLI prompts."""
    print("\nAdd Recovery Case")
    payload = {
        "bond_id": None,
        "defendant_full_name": prompt_text("Defendant full name"),
        "dob": prompt_text("DOB (YYYY-MM-DD)", required=False),
        "ssn_last_four": prompt_text("SSN last four", required=False),
        "phone": prompt_text("Phone", required=False),
        "county": prompt_text("County", required=False),
        "bond_amount": 0,
        "indemnitor_name": prompt_text("Indemnitor name", required=False),
        "indemnitor_phone": prompt_text("Indemnitor phone", required=False),
        "last_known_address": prompt_text("Last known address"),
        "employer": prompt_text("Employer", required=False),
        "vehicle": prompt_text("Vehicle", required=False),
        "associates": prompt_text("Associates", required=False),
        "social_links": prompt_text("Social links", required=False),
        "recovery_status": prompt_text("Recovery status", default="new"),
        "risk_notes": prompt_text("Risk notes", required=False),
        "notes": prompt_text("Notes", required=False),
    }
    return create_recovery_case(payload)


def list_recovery_cases(search: str | None = None) -> list[dict[str, Any]]:
    """List recovery cases optionally filtered by defendant or status."""
    query = "SELECT * FROM recovery_cases"
    params: tuple[Any, ...] = ()
    if search:
        token = f"%{search}%"
        query += " WHERE defendant_full_name LIKE ? OR recovery_status LIKE ? OR county LIKE ?"
        params = (token, token, token)
    query += " ORDER BY created_at DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return row_to_dict_list(rows)


def print_recovery_cases(search: str | None = None) -> None:
    """Display recovery cases in compact table format."""
    rows = list_recovery_cases(search)
    compact = [
        {
            "id": r["id"],
            "defendant": r["defendant_full_name"],
            "county": r["county"],
            "status": r["recovery_status"],
            "bond_id": r["bond_id"],
        }
        for r in rows
    ]
    print_rows(compact)


def update_recovery_status(case_id: int, new_status: str, risk_notes: str = "") -> bool:
    """Update status and optional risk notes for a recovery case."""
    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE recovery_cases
            SET recovery_status = ?,
                risk_notes = CASE WHEN ? = '' THEN risk_notes ELSE ? END
            WHERE id = ?
            """,
            (new_status, risk_notes, risk_notes, case_id),
        )
        if result.rowcount <= 0:
            return False
        touch_updated_at(conn, "recovery_cases", case_id)
    return True


def delete_recovery_case(case_id: int) -> bool:
    """Delete a recovery case."""
    with get_connection() as conn:
        result = conn.execute("DELETE FROM recovery_cases WHERE id = ?", (case_id,))
    return result.rowcount > 0
