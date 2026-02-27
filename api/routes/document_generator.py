"""Document Generator API Routes.

Endpoints for:
- Listing document templates
- Getting form schemas
- Generating documents from forms
- AI document analysis and conversion
"""

import uuid
from typing import Optional
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from api.dependencies.auth import require_auth
from api.middleware.tier_enforcement import require_tier
from backend.document_engine.template_engine import template_engine
from backend.document_engine.ai_analyzer import ai_analyzer
from backend.document_engine.schemas import DocumentTemplate, GeneratedDocument
from backend.document_engine.pdf_export import pdf_service

router = APIRouter(
    prefix="/document-generator",
    tags=["document-generator"],
    dependencies=[Depends(require_auth), Depends(require_tier)],
)


# ============================================================================
# Schemas
# ============================================================================

class TemplateListResponse(BaseModel):
    templates: list[DocumentTemplate]


class FormSchemaResponse(BaseModel):
    template_id: str
    form_schema: dict


class GenerateRequest(BaseModel):
    template_id: str
    form_data: dict
    project_id: Optional[str] = None


class GenerateResponse(BaseModel):
    document_id: str
    title: str
    html_url: str
    message: str


class AIAnalysisResponse(BaseModel):
    detected_type: str
    confidence: float
    suggested_template: str
    extracted_fields: dict
    formatting_issues: list[str]


# ============================================================================
# Routes
# ============================================================================

@router.get("/templates", response_model=TemplateListResponse)
def list_templates(
    folder: Optional[str] = None
) -> TemplateListResponse:
    """List all available document templates."""
    templates = template_engine.get_all_templates(folder)
    return TemplateListResponse(templates=templates)


@router.get("/templates/{template_id}/schema")
def get_form_schema(template_id: str) -> FormSchemaResponse:
    """Get the JSON schema for a template's form."""
    schema = template_engine.get_form_schema(template_id)
    if not schema:
        raise HTTPException(status_code=404, detail="Template not found")
    return FormSchemaResponse(template_id=template_id, form_schema=schema)


@router.post("/generate", response_model=GenerateResponse)
def generate_document(
    request: GenerateRequest,
    ctx=Depends(require_auth)
) -> GenerateResponse:
    """Generate a document from form data."""
    try:
        doc = template_engine.generate_document(
            template_id=request.template_id,
            form_data=request.form_data,
            created_by=ctx.email if ctx else "unknown",
            project_id=request.project_id
        )
        
        return GenerateResponse(
            document_id=str(doc.id),
            title=doc.title,
            html_url=f"/api/v1/document-generator/documents/{doc.id}/html",
            message="Document generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze", response_model=AIAnalysisResponse)
async def analyze_document(
    file: UploadFile = File(...)
) -> AIAnalysisResponse:
    """Analyze an uploaded document using AI."""
    try:
        file_data = await file.read()
        
        analysis = await ai_analyzer.analyze_document(
            file_data=BytesIO(file_data),
            filename=file.filename,
            content_type=file.content_type
        )
        
        return AIAnalysisResponse(
            detected_type=analysis.detected_type,
            confidence=analysis.confidence,
            suggested_template=analysis.suggested_template,
            extracted_fields=analysis.extracted_fields,
            formatting_issues=analysis.formatting_issues
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/convert")
async def convert_document(
    file: UploadFile = File(...),
    target_template_id: Optional[str] = None
):
    """Convert uploaded document to structured template."""
    try:
        # Analyze document
        file_data = await file.read()
        analysis = await ai_analyzer.analyze_document(
            file_data=BytesIO(file_data),
            filename=file.filename,
            content_type=file.content_type
        )
        
        # Determine target template
        target = target_template_id or analysis.suggested_template
        if not target:
            raise HTTPException(
                status_code=400, 
                detail="Could not determine target template"
            )
        
        # Convert to form data
        form_data = await ai_analyzer.convert_to_template(analysis, target)
        
        return {
            "detected_type": analysis.detected_type,
            "target_template": target,
            "form_data": form_data,
            "message": "Document converted. Review and edit before generating."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")


# ============================================================================
# HTML Preview
# ============================================================================

@router.get("/documents/{document_id}/html")
def get_document_html(document_id: str):
    """Get generated document HTML."""
    # In production, fetch from database/storage
    # For now, return placeholder
    return {"message": f"Document {document_id} HTML preview"}


# ============================================================================
# PDF Export
# ============================================================================

@router.post("/documents/{document_id}/pdf")
def export_document_pdf(
    document_id: str,
    add_watermark: bool = False,
    watermark_text: str = "DRAFT"
):
    """Export document as PDF."""
    # In production, fetch document from database
    # For now, return sample
    sample_html = """
    <!DOCTYPE html>
    <html>
    <head><title>Sample</title></head>
    <body><h1>Document Export</h1><p>PDF export working!</p></body>
    </html>
    """
    
    try:
        pdf_bytes = pdf_service.export_pdf(
            html_content=sample_html,
            add_watermark=add_watermark,
            watermark_text=watermark_text
        )
        
        return StreamingResponse(
            BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="document_{document_id}.pdf"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")
