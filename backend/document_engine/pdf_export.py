"""PDF Export Service using WeasyPrint.

Converts generated HTML documents to professional PDFs.
"""

import logging
from io import BytesIO
from pathlib import Path
from typing import Optional

WEASYPRINT_AVAILABLE = False
WEASYPRINT_ERROR = None

try:
    from weasyprint import HTML, CSS
    from weasyprint.text.fonts import FontConfiguration
    WEASYPRINT_AVAILABLE = True
except ImportError as e:
    WEASYPRINT_ERROR = str(e)
except OSError as e:
    # GTK libraries not available on Windows
    WEASYPRINT_ERROR = str(e)

logger = logging.getLogger(__name__)


class PDFExportService:
    """Export documents as PDFs."""
    
    def __init__(self):
        if not WEASYPRINT_AVAILABLE:
            logger.warning("WeasyPrint not installed. PDF export disabled.")
    
    def export_pdf(
        self,
        html_content: str,
        output_path: Optional[str] = None,
        add_watermark: bool = False,
        watermark_text: str = "DRAFT"
    ) -> bytes:
        """
        Export HTML to PDF.
        
        Args:
            html_content: HTML string to convert
            output_path: Optional file path to save
            add_watermark: Add watermark text
            watermark_text: Watermark text
            
        Returns:
            PDF bytes
        """
        if not WEASYPRINT_AVAILABLE:
            logger.warning(f"WeasyPrint not available: {WEASYPRINT_ERROR}")
            raise RuntimeError(
                "PDF export requires WeasyPrint and GTK libraries. "
                "Install with: pip install weasyprint"
            )
        
        # Add watermark if requested
        if add_watermark:
            html_content = self._add_watermark(html_content, watermark_text)
        
        # Add print-specific CSS
        html_content = self._add_print_css(html_content)
        
        # Convert to PDF
        font_config = FontConfiguration()
        html = HTML(string=html_content)
        
        pdf_bytes = html.write_pdf(font_config=font_config)
        
        # Save to file if path provided
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
            logger.info(f"PDF saved to {output_path}")
        
        return pdf_bytes
    
    def _add_watermark(self, html: str, text: str) -> str:
        """Add watermark CSS to HTML."""
        watermark_css = f"""
        <style>
        @page {{
            @bottom-center {{
                content: "{text}";
                font-size: 48pt;
                color: rgba(200, 200, 200, 0.3);
                transform: rotate(-45deg);
            }}
        }}
        </style>
        """
        
        # Insert before </head>
        if '</head>' in html:
            html = html.replace('</head>', f'{watermark_css}</head>')
        else:
            html = watermark_css + html
        
        return html
    
    def _add_print_css(self, html: str) -> str:
        """Add print-optimized CSS."""
        print_css = """
        <style>
        @page {
            size: letter;
            margin: 0.5in;
            @bottom-center {
                content: "Page " counter(page) " of " counter(pages);
                font-size: 9pt;
                color: #666;
            }
        }
        
        body {
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }
        
        .document {
            box-shadow: none !important;
            max-width: none !important;
        }
        
        /* Page break controls */
        .doc-section {
            page-break-inside: avoid;
        }
        
        .signature-row {
            page-break-inside: avoid;
        }
        
        table {
            page-break-inside: avoid;
        }
        
        tr {
            page-break-inside: avoid;
        }
        </style>
        """
        
        if '</head>' in html:
            html = html.replace('</head>', f'{print_css}</head>')
        else:
            html = print_css + html
        
        return html
    
    def get_pdf_url(self, document_id: str) -> str:
        """Get URL for downloading PDF."""
        return f"/api/v1/document-generator/documents/{document_id}/pdf"


# Global instance
pdf_service = PDFExportService()
