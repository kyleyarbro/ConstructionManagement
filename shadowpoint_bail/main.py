"""Main launcher script for ShadowPoint Bail and Recovery CLI."""

from __future__ import annotations

from shadowpoint import active_bonds, reports, recovery
from shadowpoint.data.sample_data import seed_if_empty
from shadowpoint.db import initialize_database
from shadowpoint.utils import prompt_text


def active_bonds_menu() -> None:
    """Interactive menu for active bond operations."""
    while True:
        print(
            """
=== Active Bonds ===
1) List all bonds
2) Search bonds
3) Add bond
4) Edit bond
5) Delete bond
6) Copy bond to recovery
0) Back
"""
        )
        choice = input("Choose an option: ").strip()

        if choice == "1":
            active_bonds.print_bonds()
        elif choice == "2":
            term = prompt_text("Search term", required=False)
            active_bonds.print_bonds(search=term)
        elif choice == "3":
            new_id = active_bonds.add_bond_interactive()
            print(f"Added bond #{new_id}")
        elif choice == "4":
            bond_id = int(prompt_text("Bond ID to edit"))
            ok = active_bonds.update_bond_interactive(bond_id)
            print("Updated." if ok else "Not found.")
        elif choice == "5":
            bond_id = int(prompt_text("Bond ID to delete"))
            ok = active_bonds.delete_bond(bond_id)
            print("Deleted." if ok else "Not found.")
        elif choice == "6":
            bond_id = int(prompt_text("Bond ID to copy"))
            case_id = recovery.copy_bond_to_recovery(bond_id)
            print(f"Created recovery case #{case_id}" if case_id else "Bond not found.")
        elif choice == "0":
            return
        else:
            print("Invalid option.")


def recovery_menu() -> None:
    """Interactive menu for recovery operations."""
    while True:
        print(
            """
=== Recovery ===
1) List all cases
2) Search cases
3) Add case
4) Update status
5) Delete case
0) Back
"""
        )
        choice = input("Choose an option: ").strip()

        if choice == "1":
            recovery.print_recovery_cases()
        elif choice == "2":
            term = prompt_text("Search term", required=False)
            recovery.print_recovery_cases(term)
        elif choice == "3":
            case_id = recovery.add_recovery_case_interactive()
            print(f"Added recovery case #{case_id}")
        elif choice == "4":
            case_id = int(prompt_text("Case ID"))
            status = prompt_text("New status")
            risk_notes = prompt_text("Risk notes (optional)", required=False)
            ok = recovery.update_recovery_status(case_id, status, risk_notes)
            print("Updated." if ok else "Not found.")
        elif choice == "5":
            case_id = int(prompt_text("Case ID to delete"))
            ok = recovery.delete_recovery_case(case_id)
            print("Deleted." if ok else "Not found.")
        elif choice == "0":
            return
        else:
            print("Invalid option.")


def reports_menu() -> None:
    """Interactive menu to export CSV reports."""
    while True:
        print(
            """
=== Reports ===
1) Export all active bonds
2) Export all recovery cases
3) Export upcoming court dates
4) Export open balances
0) Back
"""
        )
        choice = input("Choose an option: ").strip()

        if choice == "1":
            path = reports.export_all_active_bonds()
            print(f"Exported: {path}")
        elif choice == "2":
            path = reports.export_all_recovery_cases()
            print(f"Exported: {path}")
        elif choice == "3":
            days = int(prompt_text("Days ahead", default="30"))
            path = reports.export_upcoming_court_dates(days)
            print(f"Exported: {path}")
        elif choice == "4":
            path = reports.export_open_balances()
            print(f"Exported: {path}")
        elif choice == "0":
            return
        else:
            print("Invalid option.")


def main() -> None:
    """Initialize app data and run top-level menu."""
    initialize_database()
    seed_if_empty()

    while True:
        print(
            """
=========================================
 ShadowPoint Bail and Recovery (Local)
=========================================
1) Active Bonds
2) Recovery
3) Reports
0) Exit
"""
        )
        choice = input("Choose an option: ").strip()

        if choice == "1":
            active_bonds_menu()
        elif choice == "2":
            recovery_menu()
        elif choice == "3":
            reports_menu()
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
