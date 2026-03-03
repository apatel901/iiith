"""
Page 4: CAM Generator
Generate and download Credit Appraisal Memorandum in Word and PDF formats.
"""

import os
import sys
from datetime import datetime

import streamlit as st
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.cam_generator import CAMGenerator
from modules.risk_signals import RiskSignalAggregator


def build_company_data(session) -> dict:
    """Build company data dict from session state."""
    fin = session.get("financial_data", {})
    qual = session.get("qualitative_data", {})
    research = session.get("research_result", {})
    mca = research.get("mca_data", {}) if research else {}

    return {
        "company_name": session.get("company_name", "Rajasthan Steel Pipes Ltd"),
        "cin": mca.get("cin", fin.get("cin_number", "U27310RJ2012PLC038945")),
        "date_of_incorporation": mca.get("date_of_incorporation", "2012-03-15"),
        "company_age": mca.get("company_age", 13),
        "industry": session.get("industry", "Steel Manufacturing"),
        "registered_address": mca.get(
            "registered_address",
            "Plot No. 45, RIICO Industrial Area, Bhiwadi, Rajasthan 301019",
        ),
        "promoter_names": [
            n.strip()
            for n in session.get("promoter_names", "Rajesh Kumar Agarwal, Sunita Agarwal").split(",")
        ],
        "paid_up_capital": mca.get("paid_up_capital", 12.5),
        "wilful_defaulter": mca.get("wilful_defaulter", False),
        "management_cooperation": qual.get("management_cooperation", "Good"),
        "collateral_verified": qual.get("collateral_verified", True),
        "personal_guarantee": qual.get("personal_guarantee", True),
    }


def build_financial_data(session) -> dict:
    """Build financial data dict from session state."""
    fin = session.get("financial_data", {})
    return {
        "revenue": fin.get("revenue", 112),
        "ebitda": fin.get("ebitda", 15.2),
        "pat": fin.get("pat", 8.1),
        "total_debt": fin.get("total_debt", 52),
        "net_worth": fin.get("net_worth", 41),
        "current_assets": fin.get("current_assets", 62),
        "current_liabilities": fin.get("current_liabilities", 45),
        "interest_expense": fin.get("interest_expense", 5.2),
        "principal_repayment": fin.get("principal_repayment", 3.0),
        "loan_requested": fin.get("loan_requested", 25),
        "collateral_value": fin.get("collateral_value", 30),
        "collateral_type": "Primary: Plant & Machinery, Collateral: Commercial Property",
        "cibil_score": fin.get("cibil_score", 720),
        "capacity_utilization": fin.get("capacity_utilization", 68),
        "revenue_history": fin.get("revenue_history", [85, 98, 112]),
        "ebitda_history": fin.get("ebitda_history", [10.5, 12.8, 15.2]),
        "pat_history": fin.get("pat_history", [5.2, 6.5, 8.1]),
        "debt_history": fin.get("debt_history", [42, 48, 52]),
        "networth_history": fin.get("networth_history", [32, 36, 41]),
        "dscr_history": fin.get("dscr_history", [1.6, 1.75, 1.9]),
        "de_history": fin.get("de_history", [1.31, 1.33, 1.27]),
        "cr_history": fin.get("cr_history", [1.25, 1.32, 1.38]),
        "years": fin.get("years", ["FY 2022-23", "FY 2023-24", "FY 2024-25"]),
    }


def aggregate_risk_flags(session) -> list:
    """Aggregate all risk flags from all pillars."""
    aggregator = RiskSignalAggregator()

    gst_analysis = session.get("gst_analysis")
    if gst_analysis:
        aggregator.add_gst_flags(gst_analysis)

    research_result = session.get("research_result")
    if research_result:
        aggregator.add_research_flags(research_result)

    scoring_result = session.get("scoring_result")
    if scoring_result:
        aggregator.add_scoring_flags(scoring_result)

    return aggregator.get_risk_table(), aggregator.get_summary()


def main():
    st.set_page_config(page_title="CAM Generator | Intelli-Credit", page_icon="📋", layout="wide")

    st.markdown(
        """
        <style>
        .stApp { background-color: #0f172a; }
        h1, h2, h3 { color: #e2e8f0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("# 📋 CAM Generator")
    st.markdown("Generate and download the Credit Appraisal Memorandum.")
    st.divider()

    if "pillar_progress" not in st.session_state:
        st.session_state.pillar_progress = {
            "Data Ingestor": 0, "Research Agent": 0,
            "Credit Scoring": 0, "CAM Generator": 0,
        }

    # Check prerequisites
    scoring_result = st.session_state.get("scoring_result")
    if not scoring_result:
        st.warning(
            "Credit scoring has not been completed. Please run the Credit Scoring engine first."
        )
        st.info("You can still generate a CAM with sample data by clicking below.")

        if st.button("Generate CAM with Sample Data", use_container_width=True):
            # Run scoring with defaults
            from modules.credit_scorer import CreditScorer
            scorer = CreditScorer()
            default_fin = {
                "revenue": 112, "ebitda": 15.2, "pat": 8.1,
                "total_debt": 52, "net_worth": 41,
                "current_assets": 62, "current_liabilities": 45,
                "interest_expense": 5.2, "principal_repayment": 3.0,
                "revenue_3yr_ago": 85, "collateral_value": 30,
                "loan_requested": 25, "cibil_score": 720,
                "gst_bank_ratio": 1.08, "iou_score": 17.6,
                "promoter_risk_score": 3, "legal_risk_score": 4,
                "sector_risk_score": 3, "capacity_utilization": 68,
                "mca_charge_flag": 1, "company_age": 13,
                "personal_guarantee": True,
                "total_charge_amount": 18.5,
                "wilful_defaulter": False,
            }
            st.session_state.financial_data = default_fin
            result = scorer.score_application(default_fin)
            st.session_state.scoring_result = result
            st.session_state.five_cs = result["five_cs"]
            st.session_state.pillar_progress["Credit Scoring"] = 100
            st.rerun()
        return

    # Build all data
    company_data = build_company_data(st.session_state)
    financial_data = build_financial_data(st.session_state)
    five_cs = scoring_result.get("five_cs", {})
    risk_table, risk_summary = aggregate_risk_flags(st.session_state)

    # Audit Trail
    st.markdown("### Data Sources Used")
    audit_items = []
    if st.session_state.get("extracted_data"):
        audit_items.append("📄 PDF Document Extraction")
    if st.session_state.get("gst_analysis"):
        audit_items.append("📊 GST Cross-Verification Analysis")
    if st.session_state.get("research_result"):
        audit_items.append("🔍 AI Research Agent (Web + MCA + eCourts)")
    if st.session_state.get("qualitative_data"):
        audit_items.append("✏️ Qualitative Assessment Portal")
    if st.session_state.get("scoring_result"):
        audit_items.append("📈 XGBoost Credit Scoring + SHAP")

    if not audit_items:
        audit_items.append("📋 Sample/Default Data")

    for item in audit_items:
        st.markdown(f"- {item}")

    st.divider()

    # CAM Preview
    st.markdown("### CAM Preview")

    generator = CAMGenerator()
    generator.set_data(
        company_data=company_data,
        financial_data=financial_data,
        five_cs=five_cs,
        risk_flags=risk_table,
        scoring_result=scoring_result,
        research_result=st.session_state.get("research_result"),
    )

    sections = generator.get_preview_sections()

    for section_title, content in sections.items():
        with st.expander(f"📌 {section_title}", expanded=(section_title == "Executive Summary")):
            st.markdown(content)

    # Risk Summary
    st.divider()
    st.markdown("### Aggregated Risk Summary")

    r1, r2, r3, r4 = st.columns(4)
    with r1:
        st.metric("Total Signals", risk_summary["total_signals"])
    with r2:
        st.metric("HIGH Risk", risk_summary["high_count"])
    with r3:
        st.metric("MEDIUM Risk", risk_summary["medium_count"])
    with r4:
        ews = risk_summary["ews_score"]
        color = "🔴" if ews >= 60 else "🟡" if ews >= 30 else "🟢"
        st.metric("EWS Score", f"{color} {ews}/100")

    if risk_table:
        st.dataframe(pd.DataFrame(risk_table), use_container_width=True, hide_index=True)

    # Download Buttons
    st.divider()
    st.markdown("### Download CAM")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📝 Generate Word Document", use_container_width=True):
            with st.spinner("Generating DOCX..."):
                try:
                    docx_bytes = generator.generate_docx_bytes()
                    st.session_state._docx_bytes = docx_bytes
                    st.session_state.pillar_progress["CAM Generator"] = 100
                    st.success("Word document generated!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating DOCX: {e}")

    with col2:
        if st.button("📄 Generate PDF Document", use_container_width=True):
            with st.spinner("Generating PDF..."):
                try:
                    pdf_bytes = generator.generate_pdf_bytes()
                    st.session_state._pdf_bytes = pdf_bytes
                    st.session_state.pillar_progress["CAM Generator"] = 100
                    st.success("PDF document generated!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error generating PDF: {e}")

    with col3:
        if st.button("📧 Email CAM (Mock)", use_container_width=True):
            st.info(
                "Email functionality is simulated. In production, this would send the CAM "
                "to the designated credit committee email via SMTP/SendGrid."
            )
            st.success(
                f"Mock email sent to: credit.committee@bank.com\n\n"
                f"Subject: CAM - {company_data['company_name']} - "
                f"{datetime.now().strftime('%d %B %Y')}"
            )

    # Download buttons (appear after generation)
    dl1, dl2 = st.columns(2)

    with dl1:
        if hasattr(st.session_state, "_docx_bytes") and st.session_state._docx_bytes:
            company = company_data["company_name"].replace(" ", "_")
            st.download_button(
                label="⬇️ Download Word (.docx)",
                data=st.session_state._docx_bytes,
                file_name=f"CAM_{company}_{datetime.now().strftime('%Y%m%d')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

    with dl2:
        if hasattr(st.session_state, "_pdf_bytes") and st.session_state._pdf_bytes:
            company = company_data["company_name"].replace(" ", "_")
            st.download_button(
                label="⬇️ Download PDF (.pdf)",
                data=st.session_state._pdf_bytes,
                file_name=f"CAM_{company}_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )


main()
