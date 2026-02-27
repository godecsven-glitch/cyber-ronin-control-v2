"""PDF service — Phase 25B.

Renders a CallSheet to PDF using WeasyPrint + the existing Jinja2 template.

WeasyPrint requires system-level Cairo/Pango libraries. In environments where
those are unavailable, render_call_sheet_pdf() falls back to returning raw HTML
bytes and raises PDFUnavailableError so callers can serve HTML instead.

Storage: PDFs are written to pdf_output/ (configurable via PDF_OUTPUT_DIR env).
The pdf_path column on CallSheet stores the relative path.
"""

import os
import logging
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)

PDF_OUTPUT_DIR = Path(os.getenv("PDF_OUTPUT_DIR", "pdf_output"))


class PDFUnavailableError(RuntimeError):
    """Raised when WeasyPrint or its system dependencies are not available."""


def _get_jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html"]),
    )


def render_call_sheet_html(call_sheet) -> str:
    """Render the call sheet Jinja2 template to an HTML string.

    For locked/sent sheets that have a frozen_payload, identity and scheduling
    fields are sourced from the frozen snapshot so that post-lock edits to the
    linked milestone or project name do not mutate the rendered document.

    Relational data (crew, equipment, risks, location) is always loaded from
    the live call sheet — these are not included in the frozen snapshot.
    """
    env = _get_jinja_env()
    tmpl = env.get_template("call_sheet.html")

    # Determine whether to source identity fields from frozen_payload
    frozen = (
        call_sheet.frozen_payload
        if (
            getattr(call_sheet, "cs_status", None) in ("locked", "sent")
            and getattr(call_sheet, "frozen_payload", None)
        )
        else None
    )

    if frozen:
        production_id = frozen.get("production_id") or call_sheet.production_id
        shooting_day_id = frozen.get("shooting_day_id") or call_sheet.shooting_day_id
        version = frozen.get("version", call_sheet.version)
        cs_status = frozen.get("cs_status") or call_sheet.cs_status
        notes = frozen.get("html_content") or ""
    else:
        production_id = call_sheet.production_id
        shooting_day_id = call_sheet.shooting_day_id
        version = call_sheet.version
        cs_status = call_sheet.cs_status
        notes = call_sheet.html_content or ""

    # Build readiness data from snapshot if available
    snapshot = call_sheet.readiness_snapshot or {}
    readiness_score = snapshot.get("readiness_score", 0)
    is_ready = snapshot.get("is_ready", False)

    # Relational data always from live sheet
    location = getattr(call_sheet, "location", None)
    crew = list(getattr(call_sheet, "crew", []) or [])
    equipment = list(getattr(call_sheet, "equipment", []) or [])
    risks = list(getattr(call_sheet, "risks", []) or [])

    departments = sorted({m.department for m in crew if m.department})
    dept_heads = [m for m in crew if m.is_department_head]
    open_risks = [r for r in risks if r.status == "open"]

    version_str = f"v{version}"
    if cs_status:
        version_str += f" [{cs_status.upper()}]"

    context = {
        "production_id": production_id,
        "production_name": production_id,  # base.html header h1
        "shooting_day_id": shooting_day_id,
        "readiness_score": round(readiness_score, 1),
        "is_ready": is_ready,
        "version_display": version_str,
        "doc_status": cs_status,
        "override_flag": getattr(call_sheet, "override_flag", False),
        "override_reason": getattr(call_sheet, "override_reason", None),
        "generated_at": call_sheet.generated_at.strftime("%Y-%m-%d %H:%M UTC")
        if call_sheet.generated_at else "—",
        "budget_total": call_sheet.budget_total,
        "budget_spent": call_sheet.budget_spent,
        "budget_variance_pct": _budget_variance(call_sheet.budget_total, call_sheet.budget_spent),
        "crew": crew,
        "equipment": equipment,
        "risks": risks,
        "location": location,
        "departments": departments,
        "dept_head_count": len(dept_heads),
        "open_risk_count": len(open_risks),
        "timeline_notes": None,
        "safety_reminders": "",
        "call_sheet_notes": notes,
        "special_instructions": "",
        "risk_summary": "",
        "risk_summary_status": "pending",
        "weather_advisory": "",
        "weather_advisory_status": "pending",
    }
    return tmpl.render(**context)


def render_call_sheet_pdf(call_sheet) -> bytes:
    """Render a call sheet to PDF bytes.

    Raises PDFUnavailableError if WeasyPrint is not installed.
    Raises PDFUnavailableError if system libraries (Cairo/Pango) are missing.
    """
    html = render_call_sheet_html(call_sheet)
    try:
        import weasyprint  # noqa: PLC0415
        return weasyprint.HTML(string=html).write_pdf()
    except ImportError:
        raise PDFUnavailableError(
            "WeasyPrint is not installed. Run: pip install weasyprint"
        )
    except Exception as exc:
        raise PDFUnavailableError(f"PDF generation failed: {exc}") from exc


def save_pdf(call_sheet_id, pdf_bytes: bytes) -> str:
    """Write pdf_bytes to disk and return the relative path.

    Creates PDF_OUTPUT_DIR if it does not exist.
    """
    PDF_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"call_sheet_{call_sheet_id}.pdf"
    path = PDF_OUTPUT_DIR / filename
    path.write_bytes(pdf_bytes)
    return str(path)


def _budget_variance(total, spent) -> str | None:
    if total is None or spent is None:
        return None
    if float(total) == 0:
        return "N/A"
    pct = ((float(spent) - float(total)) / float(total)) * 100
    sign = "+" if pct >= 0 else ""
    return f"{sign}{pct:.1f}%"
