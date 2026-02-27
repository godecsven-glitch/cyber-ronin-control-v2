"""AI Document Analysis & Conversion Service.

Analyzes uploaded documents (PDF, DOCX, images) and:
1. Detects document type
2. Extracts key information
3. Suggests template mapping
4. Converts to structured data
5. Generates Yamdu-style formatted document
"""

import io
import json
import logging
from typing import Optional, BinaryIO
from pathlib import Path

from backend.document_engine.schemas import DocumentAIAnalysis, ALL_TEMPLATES

logger = logging.getLogger(__name__)

# Try to import optional AI libraries
try:
    import pypdf
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


class DocumentAIAnalyzer:
    """AI-powered document analysis and conversion."""
    
    def __init__(self):
        self.templates = {t.id: t for t in ALL_TEMPLATES}
    
    async def analyze_document(
        self,
        file_data: BinaryIO,
        filename: str,
        content_type: str
    ) -> DocumentAIAnalysis:
        """
        Analyze uploaded document and extract information.
        
        Args:
            file_data: Binary file data
            filename: Original filename
            content_type: MIME type
            
        Returns:
            DocumentAIAnalysis with detected type and extracted fields
        """
        # Extract text based on file type
        extracted_text = await self._extract_text(file_data, filename, content_type)
        
        if not extracted_text:
            return DocumentAIAnalysis(
                detected_type="unknown",
                confidence=0.0,
                extracted_fields={},
                suggested_template="",
                formatting_issues=["Could not extract text from document"]
            )
        
        # Detect document type using keyword analysis
        doc_type, confidence = self._detect_document_type(extracted_text)
        
        # Extract fields based on document type
        extracted_fields = self._extract_fields(extracted_text, doc_type)
        
        # Suggest template
        suggested_template = self._suggest_template(doc_type, extracted_fields)
        
        # Check for formatting issues
        formatting_issues = self._check_formatting(extracted_text)
        
        return DocumentAIAnalysis(
            detected_type=doc_type,
            confidence=confidence,
            extracted_fields=extracted_fields,
            suggested_template=suggested_template,
            formatting_issues=formatting_issues
        )
    
    async def _extract_text(
        self,
        file_data: BinaryIO,
        filename: str,
        content_type: str
    ) -> str:
        """Extract text from various file formats."""
        ext = Path(filename).suffix.lower()
        
        try:
            # PDF
            if ext == '.pdf' or content_type == 'application/pdf':
                if not PDF_AVAILABLE:
                    logger.warning("PyPDF not installed, cannot extract PDF text")
                    return ""
                return self._extract_pdf_text(file_data)
            
            # Word
            elif ext in ('.docx', '.doc') or content_type in (
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'application/msword'
            ):
                if not DOCX_AVAILABLE:
                    logger.warning("python-docx not installed, cannot extract DOCX text")
                    return ""
                return self._extract_docx_text(file_data)
            
            # Image (OCR)
            elif ext in ('.jpg', '.jpeg', '.png', '.tiff', '.bmp') or content_type.startswith('image/'):
                if not OCR_AVAILABLE:
                    logger.warning("PIL/pytesseract not installed, cannot OCR images")
                    return ""
                return self._extract_image_text(file_data)
            
            # Text files
            elif ext in ('.txt', '.md') or content_type.startswith('text/'):
                return file_data.read().decode('utf-8', errors='ignore')
            
            else:
                logger.warning(f"Unsupported file type: {ext}")
                return ""
                
        except Exception as e:
            logger.error(f"Text extraction error: {e}")
            return ""
    
    def _extract_pdf_text(self, file_data: BinaryIO) -> str:
        """Extract text from PDF."""
        text = []
        try:
            pdf = pypdf.PdfReader(file_data)
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
        return "\n".join(text)
    
    def _extract_docx_text(self, file_data: BinaryIO) -> str:
        """Extract text from DOCX."""
        try:
            doc = Document(file_data)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return "\n".join(text)
        except Exception as e:
            logger.error(f"DOCX extraction error: {e}")
            return ""
    
    def _extract_image_text(self, file_data: BinaryIO) -> str:
        """Extract text from image using OCR."""
        try:
            image = Image.open(file_data)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return ""
    
    def _detect_document_type(self, text: str) -> tuple:
        """
        Detect document type based on keyword analysis.
        Returns: (doc_type, confidence)
        """
        text_lower = text.lower()
        
        # Define keyword patterns for each document type
        patterns = {
            "creative_brief": ["creative brief", "target audience", "key message", "visual style"],
            "location_agreement": ["location agreement", "premises", "owner", "shoot date", "rental fee"],
            "talent_release": ["appearance release", "talent", "likeness", "compensation", "minor"],
            "callsheet": ["call sheet", "call time", "crew call", "location", "scenes"],
            "budget": ["budget", "line item", "production cost", "total", "contingency"],
            "insurance": ["certificate of insurance", "liability", "coverage", "policy"],
            "risk_assessment": ["risk assessment", "hazard", "likelihood", "severity", "control"],
            "safety_briefing": ["safety briefing", "ppe", "emergency", "hospital", "hazard"],
            "invoice": ["invoice", "amount due", "payment terms", "line items"],
            "scope_of_work": ["scope of work", "deliverables", "timeline", "assumptions"],
            "contract": ["agreement", "terms", "parties", "hereby", "witnesseth"],
        }
        
        scores = {}
        for doc_type, keywords in patterns.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            scores[doc_type] = score / len(keywords)
        
        if not scores:
            return "unknown", 0.0
        
        best_match = max(scores, key=scores.get)
        confidence = scores[best_match]
        
        return best_match, confidence
    
    def _extract_fields(self, text: str, doc_type: str) -> dict:
        """Extract structured fields from document text."""
        fields = {}
        text_lower = text.lower()
        
        # Common field extraction patterns
        extractors = {
            "project_name": [
                r"project[:\s]+([^\n]+)",
                r"production[:\s]+([^\n]+)",
                r"title[:\s]+([^\n]+)"
            ],
            "date": [
                r"date[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
                r"dated?[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})"
            ],
            "amount": [
                r"\$([\d,]+\.?\d*)",
                r"amount[:\s]+\$?([\d,]+\.?\d*)"
            ],
        }
        
        import re
        for field_name, patterns in extractors.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    fields[field_name] = match.group(1).strip()
                    break
        
        # Document-specific extraction
        if doc_type == "creative_brief":
            fields["has_target_audience"] = "target audience" in text_lower
            fields["has_objectives"] = "objective" in text_lower
            fields["word_count"] = len(text.split())
            
        elif doc_type == "budget":
            # Extract all dollar amounts
            amounts = re.findall(r"\$([\d,]+\.?\d*)", text)
            if amounts:
                fields["detected_amounts"] = amounts[:10]  # First 10 amounts
                try:
                    fields["total_detected"] = max(float(a.replace(",", "")) for a in amounts)
                except:
                    pass
        
        elif doc_type == "callsheet":
            # Try to find call times
            times = re.findall(r"(\d{1,2}:\d{2})\s*(AM|PM|am|pm)?", text)
            fields["detected_times"] = [t[0] for t in times[:5]]
        
        return fields
    
    def _suggest_template(self, doc_type: str, fields: dict) -> str:
        """Suggest the best matching template."""
        # Map detected types to template IDs
        mapping = {
            "creative_brief": "creative_brief",
            "location_agreement": "location_agreement",
            "talent_release": "talent_release",
            "callsheet": "callsheet",
            "budget": "master_budget",
            "insurance": "coi_request",
            "risk_assessment": "risk_assessment",
            "safety_briefing": "safety_briefing",
            "invoice": "invoice",
            "scope_of_work": "sow",
            "contract": "location_agreement",  # Generic contract
        }
        
        return mapping.get(doc_type, "")
    
    def _check_formatting(self, text: str) -> list:
        """Check for common formatting issues."""
        issues = []
        
        if len(text) < 50:
            issues.append("Document appears to be very short or mostly images")
        
        if text.count('\n') < 5:
            issues.append("Limited text structure detected")
        
        # Check for garbled text (OCR issues)
        gibberish_ratio = sum(1 for c in text if ord(c) > 127) / max(len(text), 1)
        if gibberish_ratio > 0.3:
            issues.append("High rate of unrecognizable characters - OCR may have issues")
        
        return issues
    
    async def convert_to_template(
        self,
        analysis: DocumentAIAnalysis,
        target_template_id: str
    ) -> dict:
        """
        Convert analyzed document to structured template data.
        
        Args:
            analysis: AI analysis result
            target_template_id: Target template to convert to
            
        Returns:
            Structured form data for the template
        """
        from backend.document_engine.schemas import TEMPLATE_FORMS
        
        form_class = TEMPLATE_FORMS.get(target_template_id)
        if not form_class:
            raise ValueError(f"Unknown template: {target_template_id}")
        
        # Create form with extracted data
        # This is a simplified mapping - in production would be more sophisticated
        form_data = {}
        
        extracted = analysis.extracted_fields
        
        # Common field mappings
        if "project_name" in extracted:
            form_data["project_name"] = extracted["project_name"]
            form_data["production_title"] = extracted["project_name"]
        
        if "date" in extracted:
            try:
                form_data["date"] = extracted["date"]
            except:
                pass
        
        # Add AI-generated suggestions
        form_data["_ai_suggestions"] = {
            "detected_type": analysis.detected_type,
            "confidence": analysis.confidence,
            "suggested_improvements": analysis.formatting_issues
        }
        
        return form_data


# Global instance
ai_analyzer = DocumentAIAnalyzer()
