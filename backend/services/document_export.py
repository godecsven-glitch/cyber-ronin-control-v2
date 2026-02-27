"""Document Export Service — HTML → PDF conversion.

Uses WeasyPrint to convert stored snapshot HTML to print-ready PDF.
Export ALWAYS uses the snapshot HTML — never re-renders from source.
This guarantees the exported PDF matches exactly what was reviewed.

WeasyPrint preserves @page CSS rules (A4, margins, page numbers).
Version metadata is embedded via the footer block defined in base.html.

Usage:
    exporter = DocumentExporter()
    pdf_bytes = exporter.export_pdf(db, call_sheet_id)
    pdf_bytes = exporter.export_pdf(db, call_sheet_id, snapshot_id=specific_uuid)
"""

import uuid

from sqlalchemy.orm import Session

from database.models import CallSheet, CallSheetSnapshot


class DocumentExporter:
    """
    Converts stored document HTML snapshots to PDF.

    Always uses the snapshot HTML — never regenerates during export.
    """

    def export_pdf(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        snapshot_id: uuid.UUID | None = None,
    ) -> bytes:
        """
        Export a call sheet document as PDF.

        Args:
            db: Active SQLAlchemy session.
            call_sheet_id: UUID of the call sheet to export.
            snapshot_id: Optional specific snapshot to export.
                         Defaults to the latest snapshot if not provided.

        Returns:
            PDF content as bytes.

        Raises:
            ValueError: If call sheet not found, no snapshot available,
                        or snapshot belongs to a different call sheet.
            ImportError: If WeasyPrint is not installed.
        """
        try:
            from weasyprint import HTML
        except ImportError as exc:
            raise ImportError(
                "WeasyPrint is required for PDF export. "
                "Install it with: pip install weasyprint"
            ) from exc

        html_content = self._resolve_snapshot_html(db, call_sheet_id, snapshot_id)

        pdf_bytes: bytes = HTML(string=html_content).write_pdf()
        return pdf_bytes

    def export_pdf_from_html(self, html_content: str) -> bytes:
        """
        Convert an HTML string directly to PDF.

        Use this for preview exports where no snapshot exists.
        Does not touch the database.

        Raises:
            ImportError: If WeasyPrint is not installed.
        """
        try:
            from weasyprint import HTML
        except ImportError as exc:
            raise ImportError(
                "WeasyPrint is required for PDF export. "
                "Install it with: pip install weasyprint"
            ) from exc

        return HTML(string=html_content).write_pdf()

    # ------------------------------------------------------------------ #
    # INTERNAL                                                             #
    # ------------------------------------------------------------------ #

    def _resolve_snapshot_html(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        snapshot_id: uuid.UUID | None,
    ) -> str:
        """
        Retrieve the HTML content to export.

        Priority:
          1. Specific snapshot by snapshot_id
          2. Latest snapshot for the call sheet
          3. html_content on CallSheet itself (fallback, not recommended)

        Raises:
            ValueError: If no renderable HTML is found.
        """
        if snapshot_id is not None:
            snapshot = db.get(CallSheetSnapshot, snapshot_id)
            if snapshot is None:
                raise ValueError(f"Snapshot {snapshot_id} not found")
            if snapshot.call_sheet_id != call_sheet_id:
                raise ValueError(
                    f"Snapshot {snapshot_id} does not belong to "
                    f"call sheet {call_sheet_id}"
                )
            if not snapshot.html_content:
                raise ValueError(
                    f"Snapshot {snapshot_id} has no rendered HTML. "
                    "Render the document before exporting."
                )
            return snapshot.html_content

        # Latest snapshot
        latest = (
            db.query(CallSheetSnapshot)
            .filter(CallSheetSnapshot.call_sheet_id == call_sheet_id)
            .order_by(CallSheetSnapshot.created_at.desc())
            .first()
        )
        if latest and latest.html_content:
            return latest.html_content

        # Fallback: html_content on CallSheet
        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")

        if call_sheet.html_content:
            return call_sheet.html_content

        raise ValueError(
            f"No rendered HTML found for CallSheet {call_sheet_id}. "
            "Call the render endpoint before exporting."
        )
