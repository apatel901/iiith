"""
Page 1: Data Ingestor
Upload & parse documents, GST data, and bank statements.
"""

import os
import sys
import tempfile

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.document_parser import DocumentParser
from modules.gst_analyzer import GSTAnalyzer


def load_sample_data():
    """Load pre-built sample data for Rajasthan Steel Pipes Ltd."""
    return {
        "revenue": 112,
        "ebitda": 15.2,
        "pat": 8.1,
        "total_debt": 52,
        "net_worth": 41,
        "current_assets": 62,
        "current_liabilities": 45,
        "interest_expense": 5.2,
        "principal_repayment": 3.0,
        "promoter_names": ["Rajesh Kumar Agarwal", "Sunita Agarwal"],
        "directors": ["Rajesh Kumar Agarwal", "Sunita Agarwal", "Amit Sharma"],
        "cin_number": "U27310RJ2012PLC038945",
        "registered_address": "Plot No. 45, RIICO Industrial Area, Bhiwadi, Rajasthan 301019",
        "industry": "Steel Manufacturing",
        "date_of_incorporation": "2012-03-15",
        "paid_up_capital": 12.5,
        "promoter_contribution_pct": 35,
        "revenue_3yr_ago": 85,
        "revenue_history": [85, 98, 112],
        "ebitda_history": [10.5, 12.8, 15.2],
        "pat_history": [5.2, 6.5, 8.1],
        "debt_history": [42, 48, 52],
        "networth_history": [32, 36, 41],
        "dscr_history": [1.6, 1.75, 1.9],
        "de_history": [1.31, 1.33, 1.27],
        "cr_history": [1.25, 1.32, 1.38],
        "years": ["FY 2022-23", "FY 2023-24", "FY 2024-25"],
    }


def render_circular_trading_gauge(score: int):
    """Render a circular trading risk gauge using plotly."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Circular Trading Risk", "font": {"size": 16, "color": "#e2e8f0"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#64748b"},
            "bar": {"color": "#38bdf8"},
            "bgcolor": "#1e293b",
            "steps": [
                {"range": [0, 30], "color": "#166534"},
                {"range": [30, 60], "color": "#854d0e"},
                {"range": [60, 100], "color": "#991b1b"},
            ],
            "threshold": {
                "line": {"color": "#ef4444", "width": 4},
                "thickness": 0.75,
                "value": 60,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor="#0f172a",
        font={"color": "#e2e8f0"},
        height=300,
    )
    return fig


def main():
    st.set_page_config(page_title="Data Ingestor | Intelli-Credit", page_icon="📄", layout="wide")

    st.markdown(
        """
        <style>
        .stApp { background-color: #0f172a; }
        h1, h2, h3 { color: #e2e8f0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("# 📄 Data Ingestor")
    st.markdown("Upload financial documents, GST returns, and bank statements for analysis.")
    st.divider()

    # Initialize session state
    if "financial_data" not in st.session_state:
        st.session_state.financial_data = {}
    if "extracted_data" not in st.session_state:
        st.session_state.extracted_data = None
    if "gst_analysis" not in st.session_state:
        st.session_state.gst_analysis = None
    if "pillar_progress" not in st.session_state:
        st.session_state.pillar_progress = {
            "Data Ingestor": 0, "Research Agent": 0,
            "Credit Scoring": 0, "CAM Generator": 0,
        }

    tab1, tab2, tab3 = st.tabs(["📑 Document Upload", "📊 GST & Bank Analysis", "✏️ Manual Entry / Review"])

    # === TAB 1: DOCUMENT UPLOAD ===
    with tab1:
        st.markdown("### Upload Financial Documents")
        st.info("Upload annual reports, financial statements, sanction letters, or legal notices (PDF).")

        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            key="pdf_uploader",
        )

        col1, col2 = st.columns([1, 1])

        with col1:
            if st.button("🔍 Parse Documents", disabled=not uploaded_files, use_container_width=True):
                parser = DocumentParser()
                all_extracted = []

                for uploaded_file in uploaded_files:
                    with st.spinner(f"Parsing {uploaded_file.name}..."):
                        # Save to temp file
                        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                            tmp.write(uploaded_file.read())
                            tmp_path = tmp.name

                        try:
                            result = parser.parse_document(tmp_path)
                            all_extracted.append(result)
                            st.success(f"Parsed: {uploaded_file.name} ({result.get('_raw_text_length', 0)} chars)")
                        except Exception as e:
                            st.error(f"Error parsing {uploaded_file.name}: {e}")
                        finally:
                            os.unlink(tmp_path)

                if all_extracted:
                    st.session_state.extracted_data = all_extracted[0]
                    # Merge into financial_data
                    sample = load_sample_data()
                    for key in sample:
                        if key not in st.session_state.financial_data:
                            if all_extracted[0].get(key) is not None:
                                st.session_state.financial_data[key] = all_extracted[0][key]
                            else:
                                st.session_state.financial_data[key] = sample[key]

        with col2:
            if st.button("📋 Load Sample Data (Rajasthan Steel Pipes)", use_container_width=True):
                sample = load_sample_data()
                st.session_state.extracted_data = sample
                st.session_state.financial_data.update(sample)
                st.success("Sample data loaded for Rajasthan Steel Pipes Ltd.")
                st.session_state.pillar_progress["Data Ingestor"] = max(
                    st.session_state.pillar_progress.get("Data Ingestor", 0), 50
                )
                st.rerun()

        # Display extracted data
        if st.session_state.extracted_data:
            st.markdown("### Extracted Data")
            data = st.session_state.extracted_data
            display_fields = {
                k: v for k, v in data.items()
                if not k.startswith("_") and not isinstance(v, list) and k not in [
                    "revenue_history", "ebitda_history", "pat_history",
                    "debt_history", "networth_history", "dscr_history",
                    "de_history", "cr_history", "years"
                ]
            }
            df_display = pd.DataFrame([display_fields]).T
            df_display.columns = ["Value"]
            df_display.index.name = "Field"
            st.dataframe(df_display, use_container_width=True)

    # === TAB 2: GST & BANK ANALYSIS ===
    with tab2:
        st.markdown("### GST & Bank Statement Cross-Verification")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### GSTR-3B Data")
            gst_file = st.file_uploader("Upload GST CSV", type=["csv"], key="gst_uploader")
            if st.button("Load Sample GST Data", key="sample_gst"):
                gst_path = os.path.join(PROJECT_ROOT, "data", "sample_gst.csv")
                if os.path.exists(gst_path):
                    st.session_state.gst_df = pd.read_csv(gst_path)
                    st.success("Sample GST data loaded.")

            if gst_file:
                st.session_state.gst_df = pd.read_csv(gst_file)
                st.success("GST data uploaded.")

        with col2:
            st.markdown("#### Bank Statement")
            bank_file = st.file_uploader("Upload Bank CSV", type=["csv"], key="bank_uploader")
            if st.button("Load Sample Bank Data", key="sample_bank"):
                bank_path = os.path.join(PROJECT_ROOT, "data", "sample_bank.csv")
                if os.path.exists(bank_path):
                    st.session_state.bank_df = pd.read_csv(bank_path)
                    st.success("Sample bank data loaded.")

            if bank_file:
                st.session_state.bank_df = pd.read_csv(bank_file)
                st.success("Bank data uploaded.")

        # Show loaded data
        if hasattr(st.session_state, "gst_df") and st.session_state.gst_df is not None:
            with st.expander("View GST Data", expanded=False):
                st.dataframe(st.session_state.gst_df, use_container_width=True)

        if hasattr(st.session_state, "bank_df") and st.session_state.bank_df is not None:
            with st.expander("View Bank Statement", expanded=False):
                st.dataframe(st.session_state.bank_df.head(20), use_container_width=True)

        # Run analysis
        gst_ready = hasattr(st.session_state, "gst_df") and st.session_state.gst_df is not None
        bank_ready = hasattr(st.session_state, "bank_df") and st.session_state.bank_df is not None

        if st.button("🔍 Run Cross-Verification", disabled=not (gst_ready and bank_ready), use_container_width=True):
            with st.spinner("Analyzing GST vs Bank data..."):
                analyzer = GSTAnalyzer()
                result = analyzer.analyze(st.session_state.gst_df, st.session_state.bank_df)
                st.session_state.gst_analysis = result

                # Update financial data with GST metrics
                st.session_state.financial_data["gst_bank_ratio"] = result["gst_bank_ratio"]
                st.session_state.financial_data["iou_score"] = result["itc_mismatch_pct"]

                st.session_state.pillar_progress["Data Ingestor"] = 100
                st.rerun()

        # Display analysis results
        if st.session_state.gst_analysis:
            result = st.session_state.gst_analysis

            st.markdown("### Cross-Verification Results")

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("GST/Bank Ratio", f"{result['gst_bank_ratio']:.2f}")
            with m2:
                st.metric("ITC Mismatch", f"{result['itc_mismatch_pct']:.1f}%")
            with m3:
                severity_color = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}
                st.metric(
                    "Overall Severity",
                    f"{severity_color.get(result['overall_severity'], '')} {result['overall_severity']}",
                )
            with m4:
                st.metric("Total Flags", result["num_flags"])

            # Circular Trading Gauge
            col1, col2 = st.columns([1, 1])
            with col1:
                fig = render_circular_trading_gauge(result["circular_risk_score"])
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                # Monthly comparison chart
                if result["monthly_comparison"]:
                    comp_df = pd.DataFrame(result["monthly_comparison"])
                    if "month" in comp_df.columns:
                        comp_df["month"] = pd.to_datetime(comp_df["month"])

                        fig2 = go.Figure()
                        fig2.add_trace(go.Bar(
                            x=comp_df["month"],
                            y=comp_df.get("declared_turnover", []),
                            name="GST Turnover",
                            marker_color="#38bdf8",
                        ))
                        fig2.add_trace(go.Bar(
                            x=comp_df["month"],
                            y=comp_df.get("monthly_bank_credits", []),
                            name="Bank Credits",
                            marker_color="#22c55e",
                        ))
                        fig2.update_layout(
                            title="Monthly: GST Turnover vs Bank Credits",
                            barmode="group",
                            paper_bgcolor="#0f172a",
                            plot_bgcolor="#1e293b",
                            font={"color": "#e2e8f0"},
                            height=300,
                        )
                        st.plotly_chart(fig2, use_container_width=True)

            # Risk Flags Table
            if result["risk_flags"]:
                st.markdown("### Risk Flags")
                for flag in result["risk_flags"]:
                    severity = flag.get("severity", "LOW")
                    emoji = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(severity, "⚪")
                    flag_type = flag.get("type", "").replace("_", " ").title()
                    st.markdown(
                        f"{emoji} **{severity}** — {flag_type}: {flag.get('explanation', '')}"
                    )

    # === TAB 3: MANUAL ENTRY / REVIEW ===
    with tab3:
        st.markdown("### Financial Data Entry & Review")
        st.info("Edit extracted values or enter data manually.")

        fin = st.session_state.financial_data or load_sample_data()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("##### Profit & Loss (₹ Cr)")
            revenue = st.number_input("Revenue (FY25)", value=float(fin.get("revenue", 112)), step=1.0)
            ebitda = st.number_input("EBITDA (FY25)", value=float(fin.get("ebitda", 15.2)), step=0.1)
            pat = st.number_input("PAT (FY25)", value=float(fin.get("pat", 8.1)), step=0.1)
            interest = st.number_input("Interest Expense", value=float(fin.get("interest_expense", 5.2)), step=0.1)

        with col2:
            st.markdown("##### Balance Sheet (₹ Cr)")
            total_debt = st.number_input("Total Debt", value=float(fin.get("total_debt", 52)), step=1.0)
            net_worth = st.number_input("Net Worth", value=float(fin.get("net_worth", 41)), step=1.0)
            current_assets = st.number_input("Current Assets", value=float(fin.get("current_assets", 62)), step=1.0)
            current_liabilities = st.number_input("Current Liabilities", value=float(fin.get("current_liabilities", 45)), step=1.0)

        with col3:
            st.markdown("##### Loan & Collateral (₹ Cr)")
            loan_requested = st.number_input("Loan Amount Requested", value=float(fin.get("loan_requested", 25)), step=1.0)
            collateral_value = st.number_input("Collateral Value", value=float(fin.get("collateral_value", 30)), step=1.0)
            principal_repayment = st.number_input("Annual Principal Repayment", value=float(fin.get("principal_repayment", 3.0)), step=0.1)
            revenue_3yr_ago = st.number_input("Revenue 3 Years Ago", value=float(fin.get("revenue_3yr_ago", 85)), step=1.0)

        cibil = st.number_input("CIBIL Commercial Score", value=int(fin.get("cibil_score", 720)), min_value=300, max_value=900, step=1)

        if st.button("💾 Save Financial Data", use_container_width=True):
            updates = {
                "revenue": revenue,
                "ebitda": ebitda,
                "pat": pat,
                "interest_expense": interest,
                "total_debt": total_debt,
                "net_worth": net_worth,
                "current_assets": current_assets,
                "current_liabilities": current_liabilities,
                "loan_requested": loan_requested,
                "collateral_value": collateral_value,
                "principal_repayment": principal_repayment,
                "revenue_3yr_ago": revenue_3yr_ago,
                "cibil_score": cibil,
            }
            # Keep existing sample data that wasn't edited
            sample = load_sample_data()
            for k, v in sample.items():
                if k not in st.session_state.financial_data:
                    st.session_state.financial_data[k] = v
            st.session_state.financial_data.update(updates)
            st.session_state.pillar_progress["Data Ingestor"] = max(
                st.session_state.pillar_progress.get("Data Ingestor", 0), 50
            )
            st.success("Financial data saved successfully!")
            st.rerun()


main()
