# ShadowPoint Bail and Recovery (Local-Only Python Project)

A practical local-only Python + SQLite project for managing:
- Active bonds
- Recovery cases
- CSV reporting
- PDF form field mapping/filling

No cloud services are required. Everything runs from your machine and stores data in a local SQLite file.

---

## Folder Structure

```text
shadowpoint_bail/
├── main.py
├── requirements.txt
├── README.md
├── shadowpoint.db                 # auto-created on first run
├── exports/                       # auto-created when reports are exported
└── shadowpoint/
    ├── __init__.py
    ├── db.py
    ├── utils.py
    ├── active_bonds.py
    ├── recovery.py
    ├── reports.py
    ├── pdf_forms.py
    └── data/
        └── sample_data.py
```

---

## Features Included

### 1) Active Bonds Module
- Add/edit/delete/search bond records.
- Tracks required fields:
  - defendant full name
  - DOB
  - SSN last four
  - phone
  - address
  - employer
  - charges
  - county
  - bond amount
  - premium
  - indemnitor name
  - indemnitor phone
  - court date
  - status
  - notes
- Also tracks `amount_paid` so open balance reporting is possible.

### 2) Recovery Module
- Separate recovery case records.
- Create recovery case manually.
- One-action copy from active bond into recovery case.
- Recovery fields include:
  - last known address
  - employer
  - vehicle
  - associates
  - social links
  - recovery status
  - risk notes

### 3) PDF Form Filler Module
- Lists fillable fields from a PDF template.
- Fills field values and writes a new PDF output file.
- Designed so you can map your bond form fields later.

### 4) Reports Module (CSV Export)
Exports to `exports/` folder:
- all active bonds
- all recovery cases
- upcoming court dates
- open balances

### 5) Sample Test Data
- On first run, sample active bonds are inserted automatically.
- One sample recovery case is auto-created by copying an active bond.

---

## Exact Install Instructions

From project root (`shadowpoint_bail/`):

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Exact Run Instructions

From project root (`shadowpoint_bail/`):

```bash
python main.py
```

What happens on first launch:
1. `shadowpoint.db` SQLite file is created.
2. Required tables are created.
3. Dummy sample records are inserted (only when DB is empty).
4. Main menu appears.

---

## Main Menu Flow

- `1) Active Bonds`
  - List all
  - Search
  - Add
  - Edit
  - Delete
  - Copy bond to recovery

- `2) Recovery`
  - List all
  - Search
  - Add
  - Update status
  - Delete

- `3) Reports`
  - Export all active bonds CSV
  - Export all recovery cases CSV
  - Export upcoming court dates CSV
  - Export open balances CSV

---

## Example PDF Form Filler Usage

Create a small helper script or run in Python shell:

```python
from shadowpoint.pdf_forms import list_pdf_fields, fill_pdf_form

fields = list_pdf_fields("forms/bond_template.pdf")
print(fields)

fill_pdf_form(
    template_path="forms/bond_template.pdf",
    output_path="forms/output/bond_filled.pdf",
    field_map={
        "DefendantName": "Marcus Allen",
        "BondAmount": "7500",
        "CourtDate": "2026-04-10",
    },
)
```

---

## Notes for Maintenance

- SQLite schema is centralized in `shadowpoint/db.py`.
- CRUD logic is separated into module files.
- CLI prompts and table printing are in `shadowpoint/utils.py`.
- Add more report exports by reusing `export_query_to_csv` in `shadowpoint/reports.py`.
- This project is intentionally simple and local-only for easy long-term maintenance.
