"""Seed local SQLite database with realistic dummy data."""

from __future__ import annotations

from ..active_bonds import create_bond, list_bonds
from ..recovery import copy_bond_to_recovery


SAMPLE_BONDS = [
    {
        "defendant_full_name": "Marcus Allen",
        "dob": "1990-04-17",
        "ssn_last_four": "4821",
        "phone": "555-0101",
        "address": "123 Maple St, Dallas, TX",
        "employer": "Northway Logistics",
        "charges": "FTA - misdemeanor theft",
        "county": "Dallas",
        "bond_amount": 7500,
        "premium": 750,
        "amount_paid": 300,
        "indemnitor_name": "Renee Allen",
        "indemnitor_phone": "555-1001",
        "court_date": "2026-04-10",
        "status": "active",
        "notes": "Client checks in weekly.",
    },
    {
        "defendant_full_name": "Tasha Monroe",
        "dob": "1987-11-02",
        "ssn_last_four": "7730",
        "phone": "555-0102",
        "address": "44 Pine Ave, Austin, TX",
        "employer": "Monroe Cleaning Services",
        "charges": "Possession controlled substance",
        "county": "Travis",
        "bond_amount": 20000,
        "premium": 2000,
        "amount_paid": 2000,
        "indemnitor_name": "Shawn Monroe",
        "indemnitor_phone": "555-1002",
        "court_date": "2026-05-03",
        "status": "active",
        "notes": "Premium paid in full.",
    },
    {
        "defendant_full_name": "Daniel Brooks",
        "dob": "1994-08-25",
        "ssn_last_four": "9923",
        "phone": "555-0103",
        "address": "87 Oak Loop, Houston, TX",
        "employer": "Gulf Coast Auto",
        "charges": "Probation violation",
        "county": "Harris",
        "bond_amount": 12000,
        "premium": 1200,
        "amount_paid": 450,
        "indemnitor_name": "Kelly Brooks",
        "indemnitor_phone": "555-1003",
        "court_date": "2026-04-02",
        "status": "at risk",
        "notes": "Missed last scheduled office check-in.",
    },
]


def seed_if_empty() -> None:
    """Insert sample data only when no active bonds exist yet."""
    if list_bonds():
        return

    inserted_ids = [create_bond(bond) for bond in SAMPLE_BONDS]

    # Seed one recovery case by copying an active bond.
    copy_bond_to_recovery(inserted_ids[-1])
