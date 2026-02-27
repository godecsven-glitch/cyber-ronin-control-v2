"""Document Template Engine - Generate production documents from web forms.

Features:
- Web form to professional document generation
- 41+ document templates matching The_Map_Pro structure
- AI document analysis and conversion
- Yamdu-style professional design
- Custom template upload and management
"""

from backend.document_engine.template_engine import DocumentTemplateEngine, template_engine
from backend.document_engine.ai_analyzer import DocumentAIAnalyzer, ai_analyzer
from backend.document_engine.schemas import (
    DocumentTemplate,
    GeneratedDocument,
    DocumentAIAnalysis,
    ALL_TEMPLATES,
    TEMPLATE_FORMS,
)

__all__ = [
    'DocumentTemplateEngine',
    'template_engine',
    'DocumentAIAnalyzer',
    'ai_analyzer',
    'DocumentTemplate',
    'GeneratedDocument',
    'ALL_TEMPLATES',
    'TEMPLATE_FORMS',
]
