"""
CAM Generator Module for Intelli-Credit.
Generates Credit Appraisal Memo documents in Word (DOCX) and PDF formats.
"""

import os
import io
from typing import Dict, List, Optional
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


class CAMGenerator:
    """Generates professional Credit Appraisal Memo documents."""

    def __init__(self):
        self.company_data = {}
        self.financial_data = {}
        self.five_cs = {}
        self.risk_flags = []
        self.scoring_result = {}
        self.research_result = {}

    def set_data(
        self,
        company_data: Dict,
        financial_data: Dict,
        five_cs: Dict,
        risk_flags: List[Dict],
        scoring_result: Dict,
        research_result: Dict = None,
    ):
        """Set all data needed for CAM generation."""
        self.company_data = company_data
        self.financial_data = financial_data
        self.five_cs = five_cs
        self.risk_flags = risk_flags
        self.scoring_result = scoring_result
        self.research_result = research_result or {}

    def generate_docx(self, output_path: str = None) -> str:
        """Generate CAM in Word DOCX format."""
        doc = Document()

        # Set default font
        style = doc.styles["Normal"]
        font = style.font
        font.name = "Calibri"
        font.size = Pt(11)

        # HEADER
        header_para = doc.add_paragraph()
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = header_para.add_run("CREDIT APPRAISAL MEMORANDUM")
        run.bold = True
        run.font.size = Pt(18)
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)

        sub_header = doc.add_paragraph()
        sub_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = sub_header.add_run("Intelli-Credit | AI-Powered Credit Appraisal Engine")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x56, 0xBD, 0xF8)

        doc.add_paragraph(f"Date: {datetime.now().strftime('%d %B %Y')}")
        doc.add_paragraph(f"Reference: CAM/{datetime.now().strftime('%Y%m%d')}/001")
        doc.add_paragraph("_" * 70)

        # 1. EXECUTIVE SUMMARY
        doc.add_heading("1. Executive Summary", level=1)
        company_name = self.company_data.get("company_name", "N/A")
        loan_amount = self.scoring_result.get("loan_limit", self.financial_data.get("loan_requested", 0))
        decision = self.scoring_result.get("decision", "PENDING")
        final_score = self.scoring_result.get("final_score", 0)
        interest_rate = self.scoring_result.get("interest_rate", 0)

        doc.add_paragraph(
            f"This Credit Appraisal Memorandum presents the assessment of "
            f"{company_name}'s application for a working capital facility of "
            f"₹{self.financial_data.get('loan_requested', 0)} Crores. "
            f"Based on comprehensive analysis using AI-driven credit scoring, "
            f"the recommendation is: {decision} with a sanctioned limit of "
            f"₹{loan_amount} Crores at an indicative interest rate of {interest_rate}% p.a. "
            f"(Final Score: {final_score}/100)."
        )

        # 2. BORROWER PROFILE
        doc.add_heading("2. Borrower Profile", level=1)
        profile_data = [
            ["Company Name", company_name],
            ["CIN", self.company_data.get("cin", "N/A")],
            ["Date of Incorporation", self.company_data.get("date_of_incorporation", "N/A")],
            ["Years in Operation", str(self.company_data.get("company_age", "N/A"))],
            ["Industry", self.company_data.get("industry", "N/A")],
            ["Registered Address", self.company_data.get("registered_address", "N/A")],
            ["Promoters", ", ".join(self.company_data.get("promoter_names", ["N/A"]))],
            ["Paid-up Capital", f"₹{self.company_data.get('paid_up_capital', 'N/A')} Cr"],
        ]

        table = doc.add_table(rows=len(profile_data), cols=2)
        table.style = "Light Shading Accent 1"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, (label, value) in enumerate(profile_data):
            table.cell(i, 0).text = label
            table.cell(i, 1).text = str(value)
            for cell in table.rows[i].cells:
                for paragraph in cell.paragraphs:
                    paragraph.style.font.size = Pt(10)

        # 3. FINANCIAL ANALYSIS
        doc.add_heading("3. Financial Analysis (3-Year)", level=1)

        fin = self.financial_data
        years = fin.get("years", ["FY 2022-23", "FY 2023-24", "FY 2024-25"])

        fin_headers = ["Particulars (₹ Cr)"] + years
        fin_rows = [
            ["Revenue"] + [str(v) for v in fin.get("revenue_history", [85, 98, 112])],
            ["EBITDA"] + [str(v) for v in fin.get("ebitda_history", [10.5, 12.8, 15.2])],
            ["PAT"] + [str(v) for v in fin.get("pat_history", [5.2, 6.5, 8.1])],
            ["Total Debt"] + [str(v) for v in fin.get("debt_history", [42, 48, 52])],
            ["Net Worth"] + [str(v) for v in fin.get("networth_history", [32, 36, 41])],
            ["DSCR"] + [str(v) for v in fin.get("dscr_history", [1.6, 1.75, 1.9])],
            ["D/E Ratio"] + [str(v) for v in fin.get("de_history", [1.31, 1.33, 1.27])],
            ["Current Ratio"] + [str(v) for v in fin.get("cr_history", [1.25, 1.32, 1.38])],
        ]

        table = doc.add_table(rows=len(fin_rows) + 1, cols=len(fin_headers))
        table.style = "Medium Grid 1 Accent 1"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        for j, header in enumerate(fin_headers):
            table.cell(0, j).text = header
            table.cell(0, j).paragraphs[0].runs[0].bold = True if table.cell(0, j).paragraphs[0].runs else False

        for i, row in enumerate(fin_rows, 1):
            for j, val in enumerate(row):
                table.cell(i, j).text = val

        # 4. FIVE Cs ASSESSMENT
        doc.add_heading("4. Five Cs Assessment", level=1)

        cs_narratives = {
            "Character": (
                f"Promoter integrity and track record assessment. "
                f"CIBIL Commercial score: {self.financial_data.get('cibil_score', 'N/A')}. "
                f"{'No' if not self.company_data.get('wilful_defaulter', False) else 'FLAGGED as'} wilful defaulter. "
                f"Management cooperation rated as: {self.company_data.get('management_cooperation', 'Good')}."
            ),
            "Capacity": (
                f"Ability to repay assessed through DSCR ({self.scoring_result.get('features', {}).get('dscr', 'N/A')}), "
                f"PAT margin ({self.scoring_result.get('features', {}).get('pat_margin', 'N/A')}), and "
                f"capacity utilization ({self.financial_data.get('capacity_utilization', 'N/A')}%)."
            ),
            "Capital": (
                f"Balance sheet strength measured by D/E ratio "
                f"({self.scoring_result.get('features', {}).get('debt_equity_ratio', 'N/A')}) and "
                f"net worth of ₹{self.financial_data.get('net_worth', 'N/A')} Cr."
            ),
            "Collateral": (
                f"Security coverage of {self.scoring_result.get('features', {}).get('collateral_coverage', 'N/A')}x. "
                f"Collateral {'independently verified' if self.company_data.get('collateral_verified', False) else 'verification pending'}. "
                f"Personal guarantee: {'Yes' if self.company_data.get('personal_guarantee', True) else 'No'}."
            ),
            "Conditions": (
                f"Sector outlook for {self.company_data.get('industry', 'N/A')}. "
                f"Sector risk score: {self.scoring_result.get('features', {}).get('sector_risk_score', 'N/A')}/10."
            ),
        }

        for c_name, score in self.five_cs.items():
            doc.add_heading(f"{c_name}: {score}/100", level=2)
            doc.add_paragraph(cs_narratives.get(c_name, ""))

        doc.add_paragraph(f"\nFinal Weighted Score: {final_score}/100")

        # 5. RISK FLAGS
        doc.add_heading("5. Risk Flags", level=1)

        if self.risk_flags:
            table = doc.add_table(rows=len(self.risk_flags) + 1, cols=3)
            table.style = "Medium Grid 1 Accent 1"
            table.cell(0, 0).text = "Severity"
            table.cell(0, 1).text = "Type"
            table.cell(0, 2).text = "Detail"

            for i, flag in enumerate(self.risk_flags, 1):
                severity = flag.get("severity", flag.get("Severity", ""))
                flag_type = flag.get("type", flag.get("Type", flag.get("rule", "")))
                detail = flag.get("detail", flag.get("Detail", flag.get("explanation", "")))
                table.cell(i, 0).text = severity
                table.cell(i, 1).text = str(flag_type).replace("_", " ").title()
                table.cell(i, 2).text = str(detail)[:100]
        else:
            doc.add_paragraph("No significant risk flags identified.")

        # 6. SECURITY & COLLATERAL
        doc.add_heading("6. Security & Collateral Details", level=1)
        collateral_value = self.financial_data.get("collateral_value", 0)
        doc.add_paragraph(
            f"Collateral Value: ₹{collateral_value} Crores\n"
            f"Collateral Coverage Ratio: {self.scoring_result.get('features', {}).get('collateral_coverage', 'N/A')}x\n"
            f"Type of Security: {self.financial_data.get('collateral_type', 'Primary: Plant & Machinery, Collateral: Commercial Property')}\n"
            f"Independent Valuation: {'Completed' if self.company_data.get('collateral_verified', False) else 'Pending'}\n"
            f"Personal Guarantee: {'Available' if self.company_data.get('personal_guarantee', True) else 'Not Available'}"
        )

        # 7. RECOMMENDATION
        doc.add_heading("7. Recommendation", level=1)

        decision_text = {
            "APPROVE": "APPROVED for sanction",
            "CONDITIONAL": "CONDITIONALLY APPROVED (subject to conditions below)",
            "REJECT": "NOT RECOMMENDED for sanction",
        }

        doc.add_paragraph(
            f"Decision: {decision_text.get(decision, decision)}\n"
            f"Sanctioned Loan Amount: ₹{loan_amount} Crores\n"
            f"Indicative Interest Rate: {interest_rate}% p.a.\n"
            f"Facility Type: Working Capital\n"
            f"Tenor: 12 months (renewable)\n"
            f"Final Credit Score: {final_score}/100"
        )

        if decision == "CONDITIONAL":
            doc.add_paragraph("\nConditions Precedent:")
            conditions = [
                "Submission of updated collateral valuation report",
                "Resolution or compounding of pending NI Act cases",
                "Promoter personal guarantee to be executed",
                "GSTR-3B filing discrepancies to be reconciled",
            ]
            for cond in conditions:
                doc.add_paragraph(f"  • {cond}")

        # 8. DECISION RATIONALE
        doc.add_heading("8. Decision Rationale (AI-Generated)", level=1)
        rationale = self.scoring_result.get("rationale", "No rationale available.")
        doc.add_paragraph(rationale)

        # FOOTER
        doc.add_paragraph("\n" + "_" * 70)
        footer = doc.add_paragraph()
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = footer.add_run(
            "Generated by Intelli-Credit AI Engine | "
            f"{datetime.now().strftime('%d %B %Y %H:%M')} | "
            "CONFIDENTIAL"
        )
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

        # Save
        if output_path is None:
            output_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data",
                f"CAM_{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.docx",
            )

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        doc.save(output_path)
        return output_path

    def generate_docx_bytes(self) -> bytes:
        """Generate DOCX and return as bytes (for Streamlit download)."""
        buffer = io.BytesIO()
        # Save to temp path first, then read
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            tmp_path = tmp.name

        self.generate_docx(tmp_path)

        with open(tmp_path, "rb") as f:
            data = f.read()

        os.unlink(tmp_path)
        return data

    def generate_pdf(self, output_path: str = None) -> str:
        """Generate CAM in PDF format using reportlab."""
        company_name = self.company_data.get("company_name", "N/A")

        if output_path is None:
            output_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data",
                f"CAM_{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
            )

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            "CAMTitle",
            parent=styles["Title"],
            fontSize=20,
            textColor=colors.HexColor("#1E3A5F"),
            spaceAfter=6,
            alignment=TA_CENTER,
        )

        subtitle_style = ParagraphStyle(
            "CAMSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#56BDF8"),
            alignment=TA_CENTER,
            spaceAfter=20,
        )

        heading_style = ParagraphStyle(
            "CAMHeading",
            parent=styles["Heading1"],
            fontSize=14,
            textColor=colors.HexColor("#1E3A5F"),
            spaceBefore=16,
            spaceAfter=8,
        )

        body_style = ParagraphStyle(
            "CAMBody",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        )

        elements = []

        # TITLE
        elements.append(Paragraph("CREDIT APPRAISAL MEMORANDUM", title_style))
        elements.append(Paragraph(
            "Intelli-Credit | AI-Powered Credit Appraisal Engine", subtitle_style
        ))
        elements.append(Paragraph(
            f"Date: {datetime.now().strftime('%d %B %Y')} | "
            f"Reference: CAM/{datetime.now().strftime('%Y%m%d')}/001",
            body_style,
        ))
        elements.append(Spacer(1, 12))

        # 1. EXECUTIVE SUMMARY
        loan_amount = self.scoring_result.get("loan_limit", self.financial_data.get("loan_requested", 0))
        decision = self.scoring_result.get("decision", "PENDING")
        final_score = self.scoring_result.get("final_score", 0)
        interest_rate = self.scoring_result.get("interest_rate", 0)

        elements.append(Paragraph("1. Executive Summary", heading_style))
        elements.append(Paragraph(
            f"This Credit Appraisal Memorandum presents the assessment of "
            f"<b>{company_name}</b>'s application for a working capital facility of "
            f"₹{self.financial_data.get('loan_requested', 0)} Crores. "
            f"Recommendation: <b>{decision}</b> — sanctioned limit of "
            f"₹{loan_amount} Crores at {interest_rate}% p.a. "
            f"(Final Score: {final_score}/100).",
            body_style,
        ))

        # 2. BORROWER PROFILE
        elements.append(Paragraph("2. Borrower Profile", heading_style))
        profile_data = [
            ["Field", "Value"],
            ["Company Name", company_name],
            ["CIN", self.company_data.get("cin", "N/A")],
            ["Incorporation", self.company_data.get("date_of_incorporation", "N/A")],
            ["Industry", self.company_data.get("industry", "N/A")],
            ["Promoters", ", ".join(self.company_data.get("promoter_names", ["N/A"]))],
        ]

        table = Table(profile_data, colWidths=[4 * cm, 13 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F7FF")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 12))

        # 3. FINANCIAL ANALYSIS
        elements.append(Paragraph("3. Financial Analysis (3-Year)", heading_style))
        fin = self.financial_data
        years = fin.get("years", ["FY 22-23", "FY 23-24", "FY 24-25"])

        fin_table_data = [
            ["Particulars (₹ Cr)"] + years,
            ["Revenue"] + [str(v) for v in fin.get("revenue_history", [85, 98, 112])],
            ["EBITDA"] + [str(v) for v in fin.get("ebitda_history", [10.5, 12.8, 15.2])],
            ["PAT"] + [str(v) for v in fin.get("pat_history", [5.2, 6.5, 8.1])],
            ["Total Debt"] + [str(v) for v in fin.get("debt_history", [42, 48, 52])],
            ["Net Worth"] + [str(v) for v in fin.get("networth_history", [32, 36, 41])],
        ]

        table = Table(fin_table_data, colWidths=[5 * cm] + [4 * cm] * len(years))
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F7FF")]),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 12))

        # 4. FIVE Cs ASSESSMENT
        elements.append(Paragraph("4. Five Cs Assessment", heading_style))
        cs_data = [["Category", "Score", "Weight", "Weighted Score"]]
        weights = {"Character": 25, "Capacity": 30, "Capital": 20, "Collateral": 15, "Conditions": 10}
        for c_name, score in self.five_cs.items():
            w = weights.get(c_name, 0)
            cs_data.append([c_name, f"{score}/100", f"{w}%", f"{score * w / 100:.1f}"])

        cs_data.append(["Final Score", f"{final_score}/100", "100%", f"{final_score:.1f}"])

        table = Table(cs_data, colWidths=[5 * cm, 3.5 * cm, 3.5 * cm, 4.5 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E0F0FF")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 12))

        # 5. RISK FLAGS
        elements.append(Paragraph("5. Risk Flags", heading_style))
        if self.risk_flags:
            rf_data = [["Severity", "Type", "Detail"]]
            for flag in self.risk_flags[:10]:
                severity = flag.get("severity", flag.get("Severity", ""))
                flag_type = str(flag.get("type", flag.get("Type", flag.get("rule", "")))).replace("_", " ").title()
                detail = str(flag.get("detail", flag.get("Detail", flag.get("explanation", ""))))[:80]
                rf_data.append([severity, flag_type, detail])

            table = Table(rf_data, colWidths=[2.5 * cm, 5 * cm, 9 * cm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FFF5F5")]),
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph("No significant risk flags identified.", body_style))

        elements.append(Spacer(1, 12))

        # 6. RECOMMENDATION
        elements.append(Paragraph("7. Recommendation", heading_style))

        decision_color = {
            "APPROVE": colors.HexColor("#22C55E"),
            "CONDITIONAL": colors.HexColor("#EAB308"),
            "REJECT": colors.HexColor("#EF4444"),
        }

        rec_style = ParagraphStyle(
            "Recommendation",
            parent=body_style,
            fontSize=12,
            textColor=decision_color.get(decision, colors.black),
        )

        elements.append(Paragraph(f"<b>Decision: {decision}</b>", rec_style))
        elements.append(Paragraph(
            f"Sanctioned Amount: ₹{loan_amount} Crores | "
            f"Interest Rate: {interest_rate}% p.a. | "
            f"Facility: Working Capital (12 months, renewable)",
            body_style,
        ))

        # 7. RATIONALE
        elements.append(Paragraph("8. Decision Rationale (AI-Generated)", heading_style))
        rationale = self.scoring_result.get("rationale", "No rationale available.")
        for line in rationale.split("\n"):
            if line.strip():
                elements.append(Paragraph(line, body_style))

        # Footer
        elements.append(Spacer(1, 30))
        footer_style = ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=7,
            textColor=colors.grey,
            alignment=TA_CENTER,
        )
        elements.append(Paragraph(
            f"Generated by Intelli-Credit AI Engine | "
            f"{datetime.now().strftime('%d %B %Y %H:%M')} | CONFIDENTIAL",
            footer_style,
        ))

        doc.build(elements)
        return output_path

    def generate_pdf_bytes(self) -> bytes:
        """Generate PDF and return as bytes (for Streamlit download)."""
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name

        self.generate_pdf(tmp_path)

        with open(tmp_path, "rb") as f:
            data = f.read()

        os.unlink(tmp_path)
        return data

    def get_preview_sections(self) -> Dict[str, str]:
        """Get CAM content organized by sections for Streamlit preview."""
        company_name = self.company_data.get("company_name", "N/A")
        loan_amount = self.scoring_result.get("loan_limit", self.financial_data.get("loan_requested", 0))
        decision = self.scoring_result.get("decision", "PENDING")
        final_score = self.scoring_result.get("final_score", 0)
        interest_rate = self.scoring_result.get("interest_rate", 0)

        sections = {
            "Executive Summary": (
                f"Assessment of {company_name}'s application for ₹{self.financial_data.get('loan_requested', 0)} Cr "
                f"working capital facility. Recommendation: **{decision}** — "
                f"₹{loan_amount} Cr at {interest_rate}% p.a. (Score: {final_score}/100)."
            ),
            "Borrower Profile": (
                f"**Company:** {company_name}\n\n"
                f"**CIN:** {self.company_data.get('cin', 'N/A')}\n\n"
                f"**Industry:** {self.company_data.get('industry', 'N/A')}\n\n"
                f"**Promoters:** {', '.join(self.company_data.get('promoter_names', ['N/A']))}\n\n"
                f"**Years in Operation:** {self.company_data.get('company_age', 'N/A')}"
            ),
            "Financial Analysis": self._format_financial_table(),
            "Five Cs Assessment": self._format_five_cs(),
            "Risk Flags": self._format_risk_flags(),
            "Security & Collateral": (
                f"**Collateral Value:** ₹{self.financial_data.get('collateral_value', 0)} Cr\n\n"
                f"**Coverage Ratio:** {self.scoring_result.get('features', {}).get('collateral_coverage', 'N/A')}x\n\n"
                f"**Verified:** {'Yes' if self.company_data.get('collateral_verified', False) else 'Pending'}\n\n"
                f"**Personal Guarantee:** {'Yes' if self.company_data.get('personal_guarantee', True) else 'No'}"
            ),
            "Recommendation": (
                f"**Decision:** {decision}\n\n"
                f"**Sanctioned Amount:** ₹{loan_amount} Cr\n\n"
                f"**Interest Rate:** {interest_rate}% p.a.\n\n"
                f"**Facility:** Working Capital (12 months, renewable)"
            ),
            "Decision Rationale": self.scoring_result.get("rationale", "No rationale available."),
        }

        return sections

    def _format_financial_table(self) -> str:
        """Format financial data as markdown table."""
        fin = self.financial_data
        years = fin.get("years", ["FY 22-23", "FY 23-24", "FY 24-25"])

        table = f"| Particulars (₹ Cr) | {' | '.join(years)} |\n"
        table += f"|{'---|' * (len(years) + 1)}\n"

        rows = {
            "Revenue": fin.get("revenue_history", [85, 98, 112]),
            "EBITDA": fin.get("ebitda_history", [10.5, 12.8, 15.2]),
            "PAT": fin.get("pat_history", [5.2, 6.5, 8.1]),
            "Total Debt": fin.get("debt_history", [42, 48, 52]),
            "Net Worth": fin.get("networth_history", [32, 36, 41]),
        }

        for label, values in rows.items():
            table += f"| {label} | {' | '.join(str(v) for v in values)} |\n"

        return table

    def _format_five_cs(self) -> str:
        """Format Five Cs as markdown."""
        text = ""
        for c_name, score in self.five_cs.items():
            text += f"**{c_name}:** {score}/100\n\n"
        text += f"\n**Final Weighted Score:** {self.scoring_result.get('final_score', 0)}/100"
        return text

    def _format_risk_flags(self) -> str:
        """Format risk flags as markdown table."""
        if not self.risk_flags:
            return "No significant risk flags identified."

        table = "| Severity | Type | Detail |\n|---|---|---|\n"
        for flag in self.risk_flags[:10]:
            severity = flag.get("severity", flag.get("Severity", ""))
            flag_type = str(flag.get("type", flag.get("Type", flag.get("rule", "")))).replace("_", " ").title()
            detail = str(flag.get("detail", flag.get("Detail", flag.get("explanation", ""))))[:80]
            table += f"| {severity} | {flag_type} | {detail} |\n"

        return table
