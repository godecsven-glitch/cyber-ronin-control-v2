"""tests/test_document_templates.py — Template system integrity tests.

Verifies:
  - All 7 templates exist on disk
  - Each document template extends base.html
  - Required deterministic section blocks are present in call_sheet.html
  - SYSTEM_LOCKED fields are marked correctly in templates
  - STRUCTURED_EDITABLE_BLOCK fields carry the correct data attributes
  - AI_SUGGESTED_BLOCK fields carry the correct data attributes
  - Template renders without Jinja2 errors given minimal context
"""

import re
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"

ALL_TEMPLATES = [
    "base.html",
    "call_sheet.html",
    "crew_list.html",
    "equipment_manifest.html",
    "budget_summary.html",
    "risk_report.html",
    "operational_notice.html",
]

DOCUMENT_TEMPLATES = [t for t in ALL_TEMPLATES if t != "base.html"]

# Required sections in call_sheet.html (fixed order, deterministic)
REQUIRED_CALL_SHEET_SECTIONS = [
    "Production Header",
    "Shooting Day Metadata",
    "Location Block",
    "Unit Assignment",
    "Timeline",
    "Crew by Department",
    "Equipment Summary",
    "Safety Contacts",
    "Risk Alerts",
    "Weather",
    "Notes",
]

# STRUCTURED_EDITABLE_BLOCK field IDs that must appear in call_sheet.html
REQUIRED_EDITABLE_FIELDS = [
    "call_sheet_notes",
    "special_instructions",
    "safety_reminders",
]

# AI_SUGGESTED_BLOCK field IDs that must appear in call_sheet.html
REQUIRED_AI_FIELDS = [
    "risk_summary",
    "weather_advisory",
]


# ============================================================================
# 1. FILE EXISTENCE
# ============================================================================

@pytest.mark.parametrize("template_name", ALL_TEMPLATES)
def test_template_file_exists(template_name):
    """All 7 template files must exist in templates/."""
    path = TEMPLATES_DIR / template_name
    assert path.exists(), f"Template missing: {path}"
    assert path.is_file(), f"Template path is not a file: {path}"


# ============================================================================
# 2. INHERITANCE — each document template extends base.html
# ============================================================================

@pytest.mark.parametrize("template_name", DOCUMENT_TEMPLATES)
def test_template_extends_base(template_name):
    """Every document template must declare {% extends 'base.html' %}."""
    content = (TEMPLATES_DIR / template_name).read_text(encoding="utf-8")
    assert 'extends "base.html"' in content or "extends 'base.html'" in content, (
        f"{template_name} does not extend base.html"
    )


# ============================================================================
# 3. FIXED SECTION ORDER — call_sheet.html must have all 11 sections
# ============================================================================

def test_call_sheet_has_all_required_sections():
    """call_sheet.html must contain all 11 deterministic section headers."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    for section in REQUIRED_CALL_SHEET_SECTIONS:
        assert section in content, (
            f"call_sheet.html missing required section: '{section}'"
        )


def test_call_sheet_section_order():
    """The 11 sections must appear in the fixed specification order."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    positions = [content.find(section) for section in REQUIRED_CALL_SHEET_SECTIONS]
    assert all(p != -1 for p in positions), "Some sections not found"
    assert positions == sorted(positions), (
        "Sections are out of required order in call_sheet.html"
    )


# ============================================================================
# 4. SYSTEM_LOCKED field markers
# ============================================================================

def test_base_defines_locked_field_style():
    """base.html must define .field-locked CSS class."""
    content = (TEMPLATES_DIR / "base.html").read_text(encoding="utf-8")
    assert ".field-locked" in content


def test_call_sheet_marks_readiness_score_as_locked():
    """Readiness score must be rendered with data-field-type=SYSTEM_LOCKED."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    assert 'data-field-type="SYSTEM_LOCKED"' in content
    assert "readiness_score" in content


def test_call_sheet_no_editable_input_for_locked_fields():
    """
    call_sheet.html must not contain an HTML input/textarea for
    SYSTEM_LOCKED fields like readiness_score or version.
    """
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    # No raw <input> or <textarea> for locked fields
    assert "<input" not in content, "call_sheet.html should not contain <input> elements"
    assert "<textarea" not in content, "call_sheet.html should not contain <textarea> elements"


# ============================================================================
# 5. STRUCTURED_EDITABLE_BLOCK markers
# ============================================================================

@pytest.mark.parametrize("field_id", REQUIRED_EDITABLE_FIELDS)
def test_call_sheet_editable_block_has_correct_attributes(field_id):
    """Editable blocks must have data-editable='true' and correct data-field-id."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    assert f'data-field-id="{field_id}"' in content, (
        f"call_sheet.html missing editable block for field '{field_id}'"
    )
    assert 'data-editable="true"' in content


def test_call_sheet_editable_blocks_have_structured_type():
    """Editable blocks must declare data-field-type=STRUCTURED_EDITABLE_BLOCK."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    assert 'data-field-type="STRUCTURED_EDITABLE_BLOCK"' in content


# ============================================================================
# 6. AI_SUGGESTED_BLOCK markers
# ============================================================================

@pytest.mark.parametrize("field_id", REQUIRED_AI_FIELDS)
def test_call_sheet_ai_block_has_correct_attributes(field_id):
    """AI suggestion blocks must have data-ai-suggested='true' and correct data-field-id."""
    content = (TEMPLATES_DIR / "call_sheet.html").read_text(encoding="utf-8")
    assert f'data-field-id="{field_id}"' in content, (
        f"call_sheet.html missing AI block for field '{field_id}'"
    )
    assert 'data-ai-suggested="true"' in content


# ============================================================================
# 7. TEMPLATE RENDERING (no Jinja2 errors with minimal context)
# ============================================================================

@pytest.fixture
def minimal_context():
    """Minimal valid context for rendering any document template."""
    return {
        "production_id": "PROD-001",
        "production_name": "Test Production",
        "shooting_day_id": "DAY-1",
        "document_type": "Call Sheet",
        "version_display": "v1.0",
        "generated_at": "2026-02-18 09:00 UTC",
        "override_flag": False,
        "override_reason": None,
        "readiness_score": 85.0,
        "is_ready": True,
        "budget_score": 100.0,
        "risk_score": 100.0,
        "equipment_score": 100.0,
        "budget_variance_pct": "2.0%",
        "budget_total": 10000.0,
        "budget_spent": 9800.0,
        "crew": [],
        "equipment": [],
        "risks": [],
        "location": None,
        "dept_head_count": 0,
        "contracts_signed": 0,
        "departments": [],
        "crew_by_department": {},
        "open_risk_count": 0,
        "resolved_risk_count": 0,
        "high_risk_count": 0,
        "medium_risk_count": 0,
        "low_risk_count": 0,
        "assigned_count": 0,
        "unassigned_count": 0,
        "conflict_count": 0,
        "call_sheet_notes": "",
        "special_instructions": "",
        "safety_reminders": "",
        "additional_comments": "",
        "crew_list_notes": "",
        "equipment_notes": "",
        "budget_notes": "",
        "risk_mitigation_notes": "",
        "notice_body": "",
        "operational_notes": "",
        "risk_summary": "",
        "risk_summary_status": "pending",
        "weather_advisory": "",
        "weather_advisory_status": "pending",
        "safety_narrative": "",
        "safety_narrative_status": "pending",
        "timeline_notes": "",
    }


@pytest.mark.parametrize("template_name", [t.replace(".html", "") for t in DOCUMENT_TEMPLATES])
def test_template_renders_without_error(template_name, minimal_context):
    """Each document template must render without raising Jinja2 errors."""
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template_file = f"{template_name}.html"
    template = env.get_template(template_file)
    html = template.render(**minimal_context)
    assert html, f"Rendered HTML is empty for template '{template_name}'"
    assert "<!DOCTYPE html>" in html


def test_override_banner_shown_when_flag_set(minimal_context):
    """When override_flag=True, override banner must be visible in rendered HTML."""
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    ctx = {**minimal_context, "override_flag": True, "override_reason": "Test override"}
    html = env.get_template("call_sheet.html").render(**ctx)
    assert "MODIFIED" in html or "OUT OF SYNC" in html, (
        "Override banner not rendered when override_flag=True"
    )
    assert "Test override" in html


def test_override_banner_hidden_when_flag_clear(minimal_context):
    """When override_flag=False, override banner content must not appear in the body."""
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    html = env.get_template("call_sheet.html").render(**minimal_context)
    # The banner CONTENT (role="alert" and "OUT OF SYNC") must NOT appear when flag is False.
    # Note: the CSS class .override-banner is always in the <style> block — that's OK.
    assert 'role="alert"' not in html, "Override banner element should not render when override_flag=False"
    assert "OUT OF SYNC" not in html
