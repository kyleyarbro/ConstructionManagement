"""Simple PDF form field inspection and filling helpers."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter


def list_pdf_fields(template_path: str) -> list[str]:
    """Return all fillable field names from a PDF template."""
    reader = PdfReader(template_path)
    fields = reader.get_fields() or {}
    return sorted(fields.keys())


def fill_pdf_form(template_path: str, output_path: str, field_map: dict[str, str]) -> Path:
    """Fill a PDF form using provided field/value mapping."""
    reader = PdfReader(template_path)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.update_page_form_field_values(writer.pages[0], field_map)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as f:
        writer.write(f)

    return out
