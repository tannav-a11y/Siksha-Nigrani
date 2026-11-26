"""
Shiksha Nigrani - Official Representation PDF Generation Service
Creates professional, neutral, factual official representation documents via ReportLab.
"""
import os
import io
from datetime import datetime
from typing import Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from app.core.config import settings


class RepresentationPDFService:
    @staticmethod
    def generate_representation_pdf(
        representation_ref: str,
        issue_tracking_no: str,
        school_name: str,
        udise_code: str,
        district_name: str,
        block_name: str,
        office_name: str,
        designation_title: str,
        category_title: str,
        factual_description: str,
        requested_action: str,
        statutory_reference: str = "Bihar Right to Public Grievance Redressal Act / Education Code",
        output_dir: Optional[str] = None
    ) -> str:
        """
        Generates formal representation PDF and returns local file path.
        """
        if not output_dir:
            output_dir = settings.PUBLIC_STORAGE_DIR
        os.makedirs(output_dir, exist_ok=True)
        filename = f"Representation_{representation_ref.replace('/', '_')}.pdf"
        filepath = os.path.join(output_dir, filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0F294A"),  # Deep Navy
            alignment=1,  # Centered
            spaceAfter=6
        )
        tagline_style = ParagraphStyle(
            "DocTagline",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#4A5568"),
            alignment=1,
            spaceAfter=15
        )
        header_meta = ParagraphStyle(
            "HeaderMeta",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#1A202C")
        )
        body_style = ParagraphStyle(
            "BodyDark",
            parent=styles["Normal"],
            fontSize=10,
            leading=15,
            textColor=colors.HexColor("#2D3748"),
            spaceAfter=8
        )
        bold_style = ParagraphStyle(
            "BodyBold",
            parent=body_style,
            fontName="Helvetica-Bold"
        )

        story = []

        # Organization Header
        story.append(Paragraph("SHIKSHA NIGRANI (शिक्षा निगरानी)", title_style))
        story.append(Paragraph("Independent Citizen-Led Public Accountability Initiative for Government Schools", tagline_style))
        story.append(Paragraph("<i>'Every Issue. Every Authority. Every Action. Accountable.'</i>", tagline_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0F294A"), spaceAfter=15))

        # Metadata Table
        date_str = datetime.utcnow().strftime("%d %B %Y")
        meta_data = [
            [Paragraph("<b>Representation Ref:</b>", header_meta), Paragraph(representation_ref, header_meta)],
            [Paragraph("<b>Issue Tracking ID:</b>", header_meta), Paragraph(issue_tracking_no, header_meta)],
            [Paragraph("<b>Date of Submission:</b>", header_meta), Paragraph(date_str, header_meta)],
            [Paragraph("<b>To:</b>", header_meta), Paragraph(f"The {designation_title},<br/>{office_name},<br/>District: {district_name}, Bihar", header_meta)],
        ]
        t = Table(meta_data, colWidths=[2.0 * inch, 4.5 * inch])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)
        story.append(Spacer(1, 15))

        # Subject Line
        subject_text = f"<b>SUBJECT:</b> Formal Representation regarding verified public-service condition at {school_name} (UDISE: {udise_code}), Block: {block_name}."
        story.append(Paragraph(subject_text, bold_style))
        story.append(Spacer(1, 10))

        # Context & Premise
        story.append(Paragraph("Respected Sir / Madam,", body_style))
        intro_text = (
            "Shiksha Nigrani is a nonpartisan, citizen-led civic accountability initiative. Following a structured "
            "independent evidence review, we bring to your official attention documented infrastructure conditions "
            f"concerning <b>{category_title}</b> at the aforementioned school facility."
        )
        story.append(Paragraph(intro_text, body_style))
        story.append(Spacer(1, 8))

        # Factual Condition
        story.append(Paragraph("<b>1. Documented Ground Condition:</b>", bold_style))
        story.append(Paragraph(factual_description, body_style))
        story.append(Spacer(1, 8))

        # Statutory Basis
        story.append(Paragraph("<b>2. Statutory Framework & Grievance Standards:</b>", bold_style))
        stat_text = (
            f"Under applicable departmental standards and the {statutory_reference}, timely grievance review and public service "
            "delivery are statutory rights of the community and students. We respectfully seek official examination."
        )
        story.append(Paragraph(stat_text, body_style))
        story.append(Spacer(1, 8))

        # Requested Action
        story.append(Paragraph("<b>3. Requested Corrective Action:</b>", bold_style))
        story.append(Paragraph(requested_action, body_style))
        story.append(Spacer(1, 8))

        # Closing and Organization Disclaimers
        story.append(Paragraph("<b>4. Communication & Public Tracking Notice:</b>", bold_style))
        notice_text = (
            "This representation has been entered into the public accountability ledger of Shiksha Nigrani. "
            "We request written communication of official action taken, acknowledgement receipts, or department enquiry findings. "
            "Responses will be updated on the public tracking portal to maintain civic trust."
        )
        story.append(Paragraph(notice_text, body_style))
        story.append(Spacer(1, 20))

        story.append(Paragraph("Faithfully submitted on behalf of Participating Citizens,<br/><b>Liaison Desk, Shiksha Nigrani</b><br/>Patna, Bihar", body_style))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CBD5E0"), spaceAfter=10))
        story.append(Paragraph("<i>Disclaimer: Shiksha Nigrani does not claim statutory administrative enforcement powers. This document represents a lawful civic representation based on verified citizen observations.</i>", tagline_style))

        doc.build(story)
        return filepath
