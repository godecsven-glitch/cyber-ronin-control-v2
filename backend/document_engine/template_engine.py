"""Document Template Engine - Generate professional production documents.

Features:
- Web form to document generation
- Yamdu-style professional design
- PDF export
- Template management
"""

import json
import logging
from datetime import datetime, date
from typing import Optional, Dict, Any
from pathlib import Path

from backend.document_engine.schemas import (
    ALL_TEMPLATES, 
    TEMPLATE_FORMS,
    GeneratedDocument,
    DocumentTemplate
)
from backend.document_engine.ai_analyzer import ai_analyzer

logger = logging.getLogger(__name__)


class DocumentTemplateEngine:
    """Engine for generating production documents from forms."""
    
    def __init__(self):
        self.templates = {t.id: t for t in ALL_TEMPLATES}
        self.form_schemas = TEMPLATE_FORMS
    
    def get_all_templates(self, folder: Optional[str] = None) -> list:
        """Get all available templates, optionally filtered by folder."""
        templates = list(self.templates.values())
        if folder:
            templates = [t for t in templates if t.folder == folder]
        return templates
    
    def get_template(self, template_id: str) -> Optional[DocumentTemplate]:
        """Get a specific template by ID."""
        return self.templates.get(template_id)
    
    def get_form_schema(self, template_id: str) -> Optional[dict]:
        """Get the JSON schema for a template's form."""
        form_class = self.form_schemas.get(template_id)
        if not form_class:
            return None
        
        # Generate JSON schema from Pydantic model
        schema = form_class.model_json_schema()
        return schema
    
    def generate_document(
        self,
        template_id: str,
        form_data: dict,
        created_by: str,
        project_id: Optional[str] = None
    ) -> GeneratedDocument:
        """
        Generate a document from form data.
        
        Args:
            template_id: Template to use
            form_data: Filled form data
            created_by: User creating the document
            project_id: Optional project association
            
        Returns:
            GeneratedDocument with HTML content
        """
        template = self.templates.get(template_id)
        if not template:
            raise ValueError(f"Template not found: {template_id}")
        
        form_class = self.form_schemas.get(template_id)
        if not form_class:
            raise ValueError(f"Form schema not found: {template_id}")
        
        # Validate form data
        validated_data = form_class(**form_data)
        
        # Generate HTML using Yamdu-style design
        html_content = self._render_yamdu_html(template, validated_data)
        
        # Create document record
        doc = GeneratedDocument(
            id=__import__('uuid').uuid4(),
            template_id=template_id,
            title=self._generate_title(template, validated_data),
            html_content=html_content,
            pdf_url=None,  # Generated separately
            created_at=datetime.now(),
            created_by=created_by,
            project_id=__import__('uuid').UUID(project_id) if project_id else None
        )
        
        return doc
    
    def _generate_title(self, template: DocumentTemplate, data: Any) -> str:
        """Generate document title from template and data."""
        # Try to get title from common fields
        title_fields = [
            'project_name', 'project_title', 'production_title',
            'deck_title', 'project', 'title'
        ]
        
        data_dict = data.model_dump() if hasattr(data, 'model_dump') else data
        
        for field in title_fields:
            if field in data_dict and data_dict[field]:
                return f"{template.name} - {data_dict[field]}"
        
        return f"{template.name} - {datetime.now().strftime('%Y-%m-%d')}"
    
    def _render_yamdu_html(self, template: DocumentTemplate, data: Any) -> str:
        """Render document using Yamdu-style professional design."""
        data_dict = data.model_dump() if hasattr(data, 'model_dump') else data
        
        # Get specific renderer based on template
        renderers = {
            'creative_brief': self._render_creative_brief,
            'location_agreement': self._render_location_agreement,
            'talent_release': self._render_talent_release,
            'callsheet': self._render_callsheet,
            'master_budget': self._render_budget,
            'invoice': self._render_invoice,
            'sow': self._render_sow,
            # Add more as needed
        }
        
        renderer = renderers.get(template.id, self._render_generic)
        return renderer(template, data_dict)
    
    def _render_yamdu_header(self, title: str, subtitle: str = "") -> str:
        """Yamdu-style document header."""
        return f"""
        <div class="doc-header">
            <div class="doc-brand">
                <div class="doc-logo">CR</div>
                <div class="doc-company">Cyber Ronin Control</div>
            </div>
            <div class="doc-title-section">
                <h1 class="doc-title">{title}</h1>
                {f'<p class="doc-subtitle">{subtitle}</p>' if subtitle else ''}
            </div>
            <div class="doc-meta">
                <span class="doc-date">{datetime.now().strftime('%B %d, %Y')}</span>
            </div>
        </div>
        """
    
    def _render_yamdu_footer(self) -> str:
        """Yamdu-style document footer."""
        return f"""
        <div class="doc-footer">
            <p>Generated by Cyber Ronin Control</p>
            <p class="doc-confidential">CONFIDENTIAL - Internal Use Only</p>
        </div>
        """
    
    def _render_creative_brief(self, template: DocumentTemplate, data: dict) -> str:
        """Render Creative Brief in Yamdu style."""
        sections = []
        
        # Header
        sections.append(self._render_yamdu_header(
            "Creative Brief",
            data.get('project_name', 'New Project')
        ))
        
        # Client Info
        sections.append(f"""
        <div class="doc-section">
            <h2>📋 Project Overview</h2>
            <div class="info-grid">
                <div class="info-item">
                    <label>Project</label>
                    <value>{data.get('project_name', 'N/A')}</value>
                </div>
                <div class="info-item">
                    <label>Client</label>
                    <value>{data.get('client_name', 'N/A')}</value>
                </div>
                <div class="info-item">
                    <label>Budget Range</label>
                    <value>{data.get('budget_range', 'TBD')}</value>
                </div>
                <div class="info-item">
                    <label>Timeline</label>
                    <value>{data.get('timeline', 'TBD')}</value>
                </div>
            </div>
        </div>
        """)
        
        # Background
        if data.get('background'):
            sections.append(f"""
            <div class="doc-section">
                <h2>🎯 Background</h2>
                <p class="doc-text">{data['background']}</p>
            </div>
            """)
        
        # Objectives
        if data.get('objectives'):
            obj_list = ''.join(f'<li>{obj}</li>' for obj in data['objectives'])
            sections.append(f"""
            <div class="doc-section">
                <h2>🎯 Objectives</h2>
                <ul class="doc-list">{obj_list}</ul>
            </div>
            """)
        
        # Target Audience
        if data.get('target_audience'):
            sections.append(f"""
            <div class="doc-section highlight">
                <h2>👥 Target Audience</h2>
                <p class="doc-text">{data['target_audience']}</p>
            </div>
            """)
        
        # Key Message
        if data.get('key_message'):
            sections.append(f"""
            <div class="doc-section highlight-box">
                <h2>💡 Key Message</h2>
                <p class="key-message">"{data['key_message']}"</p>
            </div>
            """)
        
        # Tone & Style
        if data.get('tone_style'):
            sections.append(f"""
            <div class="doc-section">
                <h2>🎨 Tone & Style</h2>
                <p class="doc-text">{data['tone_style']}</p>
            </div>
            """)
        
        # Deliverables
        if data.get('deliverables'):
            deliv_list = ''.join(f'<li>{d}</li>' for d in data['deliverables'])
            sections.append(f"""
            <div class="doc-section">
                <h2>📦 Deliverables</h2>
                <ul class="doc-list">{deliv_list}</ul>
            </div>
            """)
        
        # Mandatories
        if data.get('mandatories'):
            man_list = ''.join(f'<li>{m}</li>' for m in data['mandatories'])
            sections.append(f"""
            <div class="doc-section warning">
                <h2>⚠️ Mandatories</h2>
                <ul class="doc-list">{man_list}</ul>
            </div>
            """)
        
        # Visual References
        if data.get('visual_references'):
            refs = ''.join(f'<a href="{r}" class="ref-link">{r}</a>' for r in data['visual_references'])
            sections.append(f"""
            <div class="doc-section">
                <h2>🔗 Visual References</h2>
                <div class="ref-links">{refs}</div>
            </div>
            """)
        
        # Footer
        sections.append(self._render_yamdu_footer())
        
        return self._wrap_document(' '.join(sections), 'creative-brief')
    
    def _render_location_agreement(self, template: DocumentTemplate, data: dict) -> str:
        """Render Location Agreement in Yamdu style."""
        sections = []
        
        sections.append(self._render_yamdu_header(
            "Location Agreement",
            data.get('location_name', 'Location')
        ))
        
        # Parties
        sections.append(f"""
        <div class="doc-section contract-parties">
            <h2>Agreement Parties</h2>
            <div class="party-box">
                <strong>Production Company:</strong> {data.get('production_company', '')}<br>
                <strong>Production:</strong> {data.get('production_title', '')}
            </div>
            <div class="party-box">
                <strong>Location Owner:</strong> {data.get('owner_name', '')}<br>
                <strong>Property:</strong> {data.get('location_name', '')}<br>
                <strong>Address:</strong> {data.get('location_address', '')}
            </div>
        </div>
        """)
        
        # Shoot Details
        shoot_dates = ', '.join(str(d) for d in data.get('shoot_dates', []))
        sections.append(f"""
        <div class="doc-section">
            <h2>📅 Shoot Details</h2>
            <div class="info-grid">
                <div class="info-item">
                    <label>Shoot Dates</label>
                    <value>{shoot_dates}</value>
                </div>
                <div class="info-item">
                    <label>Shoot Times</label>
                    <value>{data.get('shoot_times', 'TBD')}</value>
                </div>
                <div class="info-item">
                    <label>Crew Size</label>
                    <value>{data.get('crew_size', 'TBD')}</value>
                </div>
                <div class="info-item">
                    <label>Location Type</label>
                    <value>{data.get('location_type', '')}</value>
                </div>
            </div>
        </div>
        """)
        
        # Financial
        sections.append(f"""
        <div class="doc-section financial">
            <h2>💰 Financial Terms</h2>
            <table class="doc-table">
                <tr><td>Location Fee</td><td class="amount">${data.get('location_fee', 0):,.2f}</td></tr>
                <tr><td>Security Deposit</td><td class="amount">${data.get('security_deposit', 0) or 0:,.2f}</td></tr>
                <tr class="total"><td>Total</td><td class="amount">${data.get('location_fee', 0) + (data.get('security_deposit') or 0):,.2f}</td></tr>
            </table>
            <p><strong>Payment Terms:</strong> {data.get('payment_terms', '')}</p>
        </div>
        """)
        
        # Terms
        sections.append(f"""
        <div class="doc-section terms">
            <h2>📋 Terms & Conditions</h2>
            <div class="term-item">
                <h4>Insurance Requirement</h4>
                <p>{data.get('insurance_requirement', '')}</p>
            </div>
            <div class="term-item">
                <h4>Damage Protection</h4>
                <p>{data.get('damage_protection', '')}</p>
            </div>
            <div class="term-item">
                <h4>Cancellation Policy</h4>
                <p>{data.get('cancellation_policy', '')}</p>
            </div>
        </div>
        """)
        
        # Signature
        sections.append(f"""
        <div class="doc-section signatures">
            <h2>✍️ Signatures</h2>
            <div class="signature-row">
                <div class="signature-block">
                    <label>Location Owner</label>
                    <div class="signature-line"></div>
                    <p>{data.get('owner_name', '')}</p>
                    <p class="date">Date: {data.get('date_signed', '_________')}</p>
                </div>
                <div class="signature-block">
                    <label>Producer</label>
                    <div class="signature-line"></div>
                    <p>{data.get('producer_signature', '')}</p>
                    <p class="date">Date: {data.get('date_signed', '_________')}</p>
                </div>
            </div>
        </div>
        """)
        
        sections.append(self._render_yamdu_footer())
        
        return self._wrap_document(' '.join(sections), 'location-agreement')
    
    def _render_talent_release(self, template: DocumentTemplate, data: dict) -> str:
        """Render Talent Release in Yamdu style."""
        # Similar structure to location agreement
        sections = [self._render_yamdu_header(
            "Talent Appearance Release",
            data.get('production_title', '')
        )]
        
        sections.append(f"""
        <div class="doc-section legal">
            <p class="legal-intro">
                I, <strong>{data.get('talent_name', '_________________')}</strong>, 
                grant {data.get('production_company', 'the Production Company')} 
                the right to use my likeness in the production titled 
                "{data.get('production_title', '')}".
            </p>
        </div>
        """)
        
        # Usage rights
        media = ', '.join(data.get('media_types', ['All media']))
        territories = ', '.join(data.get('territories', ['Worldwide']))
        
        sections.append(f"""
        <div class="doc-section">
            <h2>📄 Usage Rights Granted</h2>
            <div class="rights-grid">
                <div class="right-item">
                    <label>Media Types</label>
                    <value>{media}</value>
                </div>
                <div class="right-item">
                    <label>Territories</label>
                    <value>{territories}</value>
                </div>
                <div class="right-item">
                    <label>Usage Period</label>
                    <value>{data.get('usage_period', 'Perpetuity')}</value>
                </div>
                <div class="right-item">
                    <label>Compensation</label>
                    <value>${data.get('compensation_amount', 0):,.2f}</value>
                </div>
            </div>
        </div>
        """)
        
        # Guardian section if minor
        if data.get('is_minor'):
            sections.append(f"""
            <div class="doc-section guardian">
                <h2>👨‍👩‍👧 Guardian Consent</h2>
                <p>
                    As parent/legal guardian of {data.get('talent_name', '')}, 
                    I consent to their participation.
                </p>
                <p><strong>Guardian:</strong> {data.get('guardian_name', '')} ({data.get('guardian_relationship', '')})</p>
            </div>
            """)
        
        sections.append(self._render_yamdu_footer())
        
        return self._wrap_document(' '.join(sections), 'talent-release')
    
    def _render_callsheet(self, template: DocumentTemplate, data: dict) -> str:
        """Render Call Sheet (integrate with existing call sheet engine)."""
        # Reference existing call sheet template
        return f"""
        <div class="call-sheet-yamdu">
            {self._render_yamdu_header('Call Sheet', data.get('production_title', ''))}
            
            <div class="doc-section">
                <h2>📅 {data.get('shoot_date', '')}</h2>
                <div class="info-grid">
                    <div class="info-item large">
                        <label>Location</label>
                        <value>{data.get('location_name', '')}<br>{data.get('location_address', '')}</value>
                    </div>
                    <div class="info-item">
                        <label>General Call</label>
                        <value class="time">{data.get('general_call', '')}</value>
                    </div>
                </div>
            </div>
            
            <div class="doc-section">
                <h2>👥 Talent Calls</h2>
                <table class="doc-table crew-table">
                    <thead>
                        <tr><th>Name</th><th>Character</th><th>Call</th><th>Set</th></tr>
                    </thead>
                    <tbody>
                        {''.join(f'<tr><td>{t.get("name")}</td><td>{t.get("character")}</td><td class="time">{t.get("call_time")}</td><td class="time">{t.get("set_time")}</td></tr>' for t in data.get('talent_calls', []))}
                    </tbody>
                </table>
            </div>
            
            {self._render_yamdu_footer()}
        </div>
        """
    
    def _render_budget(self, template: DocumentTemplate, data: dict) -> str:
        """Render Master Budget in Yamdu style."""
        # Budget table rendering
        return self._render_generic(template, data)  # Placeholder
    
    def _render_invoice(self, template: DocumentTemplate, data: dict) -> str:
        """Render Invoice in Yamdu style."""
        # Invoice rendering
        return self._render_generic(template, data)  # Placeholder
    
    def _render_sow(self, template: DocumentTemplate, data: dict) -> str:
        """Render Scope of Work in Yamdu style."""
        return self._render_generic(template, data)  # Placeholder
    
    def _render_generic(self, template: DocumentTemplate, data: dict) -> str:
        """Generic renderer for any document type."""
        sections = [self._render_yamdu_header(template.name)]
        
        # Render all fields
        for key, value in data.items():
            if key.startswith('_') or value is None:
                continue
            
            label = key.replace('_', ' ').title()
            
            if isinstance(value, list):
                items = ''.join(f'<li>{item}</li>' for item in value if item)
                sections.append(f"""
                <div class="doc-section">
                    <h2>{label}</h2>
                    <ul class="doc-list">{items}</ul>
                </div>
                """)
            elif isinstance(value, dict):
                # Skip complex nested objects in generic renderer
                continue
            else:
                sections.append(f"""
                <div class="doc-section">
                    <h2>{label}</h2>
                    <p class="doc-text">{value}</p>
                </div>
                """)
        
        sections.append(self._render_yamdu_footer())
        return self._wrap_document(' '.join(sections), 'generic')
    
    def _wrap_document(self, content: str, doc_type: str) -> str:
        """Wrap content in full HTML document with Yamdu styling."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
    <style>
        /* Yamdu-style Professional Document CSS */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        :root {{
            --primary: #6366f1;
            --primary-light: #e0e7ff;
            --text-primary: #1f2937;
            --text-secondary: #6b7280;
            --border: #e5e7eb;
            --bg-card: #ffffff;
            --bg-muted: #f9fafb;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: var(--text-primary);
            background: #f3f4f6;
            padding: 40px;
        }}
        
        .document {{
            max-width: 210mm;
            margin: 0 auto;
            background: white;
            padding: 40px;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        }}
        
        /* Header */
        .doc-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            padding-bottom: 20px;
            border-bottom: 3px solid var(--primary);
            margin-bottom: 30px;
        }}
        
        .doc-brand {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        
        .doc-logo {{
            width: 40px;
            height: 40px;
            background: var(--primary);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 16px;
            border-radius: 8px;
        }}
        
        .doc-company {{
            font-weight: 600;
            font-size: 12px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .doc-title {{
            font-size: 24px;
            font-weight: 700;
            color: var(--text-primary);
            margin: 0;
        }}
        
        .doc-subtitle {{
            font-size: 14px;
            color: var(--text-secondary);
            margin-top: 4px;
        }}
        
        .doc-meta {{
            text-align: right;
        }}
        
        .doc-date {{
            font-size: 12px;
            color: var(--text-secondary);
        }}
        
        /* Sections */
        .doc-section {{
            margin-bottom: 24px;
            padding: 20px;
            background: var(--bg-card);
            border-radius: 8px;
            border: 1px solid var(--border);
        }}
        
        .doc-section h2 {{
            font-size: 14px;
            font-weight: 600;
            color: var(--primary);
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .doc-section.highlight {{
            background: var(--primary-light);
            border-color: var(--primary);
        }}
        
        .doc-section.highlight-box {{
            background: linear-gradient(135deg, var(--primary-light) 0%, #ffffff 100%);
            border-left: 4px solid var(--primary);
        }}
        
        .doc-section.warning {{
            background: #fff7ed;
            border-color: var(--warning);
        }}
        
        /* Text */
        .doc-text {{
            color: var(--text-primary);
            line-height: 1.7;
        }}
        
        .key-message {{
            font-size: 16px;
            font-weight: 500;
            font-style: italic;
            color: var(--primary);
            padding: 16px;
            background: rgba(99, 102, 241, 0.05);
            border-radius: 6px;
        }}
        
        /* Lists */
        .doc-list {{
            list-style: none;
            padding: 0;
        }}
        
        .doc-list li {{
            padding: 8px 0;
            padding-left: 24px;
            position: relative;
        }}
        
        .doc-list li::before {{
            content: "→";
            position: absolute;
            left: 0;
            color: var(--primary);
            font-weight: 600;
        }}
        
        /* Info Grid */
        .info-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }}
        
        .info-item {{
            padding: 12px;
            background: var(--bg-muted);
            border-radius: 6px;
        }}
        
        .info-item.large {{
            grid-column: span 2;
        }}
        
        .info-item label {{
            display: block;
            font-size: 10px;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            margin-bottom: 4px;
        }}
        
        .info-item value {{
            font-size: 13px;
            color: var(--text-primary);
        }}
        
        .info-item value.time {{
            font-family: monospace;
            font-weight: 600;
            color: var(--primary);
        }}
        
        /* Tables */
        .doc-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
        }}
        
        .doc-table th {{
            text-align: left;
            padding: 10px;
            font-size: 10px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-secondary);
            border-bottom: 2px solid var(--border);
        }}
        
        .doc-table td {{
            padding: 10px;
            border-bottom: 1px solid var(--border);
        }}
        
        .doc-table .amount {{
            text-align: right;
            font-family: monospace;
        }}
        
        .doc-table .total {{
            font-weight: 700;
            background: var(--bg-muted);
        }}
        
        /* Signatures */
        .signatures {{
            margin-top: 40px;
        }}
        
        .signature-row {{
            display: flex;
            gap: 40px;
            margin-top: 20px;
        }}
        
        .signature-block {{
            flex: 1;
        }}
        
        .signature-block label {{
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
            margin-bottom: 8px;
            display: block;
        }}
        
        .signature-line {{
            border-bottom: 1px solid var(--text-primary);
            height: 40px;
            margin-bottom: 8px;
        }}
        
        .signature-block .date {{
            font-size: 11px;
            color: var(--text-secondary);
        }}
        
        /* Footer */
        .doc-footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid var(--border);
            text-align: center;
            font-size: 10px;
            color: var(--text-secondary);
        }}
        
        .doc-confidential {{
            margin-top: 8px;
            font-weight: 600;
            color: var(--danger);
        }}
        
        /* Print styles */
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .document {{
                box-shadow: none;
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="document {doc_type}">
        {content}
    </div>
</body>
</html>"""


# Global instance
template_engine = DocumentTemplateEngine()
