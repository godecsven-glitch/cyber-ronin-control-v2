"""Phase 26 — UI Routes.

Serves Jinja2 HTML pages for the Cyber Ronin Control interface.

All pages are HTML shells — data is loaded client-side via fetch to the
existing API endpoints. No server-side data fetching in these routes.
No auth enforced at this layer (auth guard runs in the browser via api.js).

Routes:
  GET /ui/login                     → login page
  GET /ui/dashboard                 → org dashboard
  GET /ui/productions/new           → SHOGUN generate form
  GET /ui/productions/{id}          → production detail (loads from localStorage)
  GET /ui/alerts                    → alerts page
  GET /ui/audit                     → audit log page
  GET /ui/settings                  → settings page
  GET /ui                           → redirect to /ui/dashboard
  GET /ui/projects                  → project list
  GET /ui/projects/new              → create project form
  GET /ui/projects/{project_id}     → project detail
  GET /ui/call-sheets               → call sheets list
  GET /ui/call-sheets/{id}          → call sheet engine
  GET /ui/locations                 → location database (Phase 26 stub)
  GET /ui/crew                      → crew roster (Phase 26 stub)
  GET /ui/script                    → script editor (Phase 26 stub)
  GET /ui/shooting-schedule         → shooting schedule / strip board (Phase 26 stub)
  GET /ui/production-calendar       → production calendar / Gantt (Phase 26 stub)
  GET /ui/documents                 → document center
"""

from typing import Optional
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/ui", tags=["ui"])

templates = Jinja2Templates(directory="templates")


@router.get("", response_class=RedirectResponse, include_in_schema=False)
async def ui_root():
    return RedirectResponse(url="/ui/dashboard")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("ui/login.html", {"request": request})


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("ui/register.html", {"request": request})


@router.get("/verify-email", response_class=HTMLResponse)
async def verify_email_page(request: Request):
    return templates.TemplateResponse("ui/verify_email.html", {"request": request})


@router.get("/google-callback", response_class=HTMLResponse)
async def google_callback_page(request: Request):
    return templates.TemplateResponse("ui/google_callback.html", {"request": request})


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("ui/dashboard.html", {"request": request})


@router.get("/productions/new", response_class=HTMLResponse)
async def productions_new_page(request: Request):
    return templates.TemplateResponse("ui/productions_new.html", {"request": request})


@router.get("/productions/{production_id}", response_class=HTMLResponse)
async def production_detail_page(request: Request, production_id: str):
    return templates.TemplateResponse(
        "ui/project_detail.html",
        {"request": request, "production_id": production_id},
    )


@router.get("/projects", response_class=HTMLResponse)
async def projects_page(request: Request):
    return templates.TemplateResponse("ui/projects.html", {"request": request})


@router.get("/projects/new", response_class=HTMLResponse)
async def projects_new_page(request: Request):
    return templates.TemplateResponse("ui/project_new.html", {"request": request})


@router.get("/projects/{project_id}", response_class=HTMLResponse)
async def project_detail_page(request: Request, project_id: str):
    return templates.TemplateResponse(
        "ui/project_detail.html",
        {"request": request, "project_id": project_id},
    )


@router.get("/alerts", response_class=HTMLResponse)
async def alerts_page(request: Request):
    return templates.TemplateResponse("ui/alerts.html", {"request": request})


@router.get("/audit", response_class=HTMLResponse)
async def audit_page(request: Request):
    return templates.TemplateResponse("ui/audit.html", {"request": request})


@router.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    return templates.TemplateResponse("ui/settings.html", {"request": request})


@router.get("/call-sheets", response_class=HTMLResponse)
async def call_sheets_page(request: Request):
    return templates.TemplateResponse("ui/call_sheets.html", {"request": request})


@router.get("/call-sheets/{call_sheet_id}", response_class=HTMLResponse)
async def call_sheet_detail_page(request: Request, call_sheet_id: str):
    return templates.TemplateResponse(
        "ui/call_sheet_engine.html",
        {"request": request, "call_sheet_id": call_sheet_id},
    )


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 26 — New Production Tool Pages
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/locations", response_class=HTMLResponse)
async def locations_page(request: Request):
    return templates.TemplateResponse("ui/locations.html", {"request": request})


@router.get("/crew", response_class=HTMLResponse)
async def crew_page(request: Request):
    return templates.TemplateResponse("ui/crew.html", {"request": request})


@router.get("/script", response_class=HTMLResponse)
async def script_page(request: Request):
    return templates.TemplateResponse("ui/script.html", {"request": request})


@router.get("/shooting-schedule", response_class=HTMLResponse)
async def shooting_schedule_page(request: Request):
    return templates.TemplateResponse("ui/shooting_schedule.html", {"request": request})


@router.get("/production-calendar", response_class=HTMLResponse)
async def production_calendar_page(request: Request):
    return templates.TemplateResponse("ui/production_calendar.html", {"request": request})


# ═══════════════════════════════════════════════════════════════════════════════
# Document Center — Production Document Management
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/documents", response_class=HTMLResponse)
async def documents_page(request: Request):
    return templates.TemplateResponse("ui/documents.html", {"request": request})


@router.get("/storage-settings", response_class=HTMLResponse)
async def storage_settings_page(request: Request):
    return templates.TemplateResponse("ui/storage-settings.html", {"request": request})


@router.get("/document-templates", response_class=HTMLResponse)
async def document_templates_page(request: Request):
    return templates.TemplateResponse("ui/document_templates.html", {"request": request})


@router.get("/document-templates/{template_id}/form", response_class=HTMLResponse)
async def document_form_page(request: Request, template_id: str, project_id: Optional[str] = None):
    from backend.document_engine.template_engine import template_engine
    template = template_engine.get_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return templates.TemplateResponse(
        "ui/document_form.html",
        {
            "request": request,
            "template_id": template_id,
            "template_name": template.name,
            "template_icon": template.icon,
            "template_folder": template.folder.replace('-', ' ').title(),
            "project_id": project_id
        }
    )
