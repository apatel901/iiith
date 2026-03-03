"""
Page 2: Research Agent
AI-powered web research + qualitative input portal.
"""

import os
import sys

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.research_agent import ResearchAgent


def render_risk_gauge(score: int, title: str, max_val: int = 10):
    """Render a risk score gauge."""
    color = "#22c55e" if score <= 3 else "#eab308" if score <= 6 else "#ef4444"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": title, "font": {"size": 14, "color": "#e2e8f0"}},
        number={"suffix": f"/{max_val}", "font": {"color": color}},
        gauge={
            "axis": {"range": [0, max_val], "tickcolor": "#64748b"},
            "bar": {"color": color},
            "bgcolor": "#1e293b",
            "steps": [
                {"range": [0, 3], "color": "#14532d"},
                {"range": [3, 6], "color": "#713f12"},
                {"range": [6, 10], "color": "#7f1d1d"},
            ],
        },
    ))
    fig.update_layout(
        paper_bgcolor="#0f172a",
        font={"color": "#e2e8f0"},
        height=250,
        margin=dict(t=60, b=20, l=20, r=20),
    )
    return fig


def compute_qualitative_adjustments(qual: dict) -> dict:
    """Compute score adjustments from qualitative inputs."""
    adjustments = {}

    capacity_util = qual.get("capacity_utilization", 65)
    if capacity_util < 50:
        adjustments["Capacity (low utilization)"] = -15

    management = qual.get("management_cooperation", "Good")
    if management == "Poor":
        adjustments["Character (poor management)"] = -20
    elif management == "Average":
        adjustments["Character (avg management)"] = -5

    if qual.get("collateral_verified", False):
        adjustments["Collateral (verified)"] = +10

    legal_cases = qual.get("legal_cases_count", 0)
    if legal_cases > 5:
        adjustments["Character (excess litigation)"] = -15
    elif legal_cases > 2:
        adjustments["Character (some litigation)"] = -5

    if not qual.get("personal_guarantee", True):
        adjustments["Collateral (no PG)"] = -10

    return adjustments


def main():
    st.set_page_config(page_title="Research Agent | Intelli-Credit", page_icon="🔍", layout="wide")

    st.markdown(
        """
        <style>
        .stApp { background-color: #0f172a; }
        h1, h2, h3 { color: #e2e8f0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("# 🔍 Research Agent")
    st.markdown("AI-powered web research on company, promoters, and sector risks.")
    st.divider()

    if "research_result" not in st.session_state:
        st.session_state.research_result = None
    if "qualitative_data" not in st.session_state:
        st.session_state.qualitative_data = {}
    if "pillar_progress" not in st.session_state:
        st.session_state.pillar_progress = {
            "Data Ingestor": 0, "Research Agent": 0,
            "Credit Scoring": 0, "CAM Generator": 0,
        }

    # === RESEARCH INPUTS ===
    st.markdown("### Company Information")
    col1, col2 = st.columns(2)

    with col1:
        company_name = st.text_input(
            "Company Name",
            value=st.session_state.get("company_name", "Rajasthan Steel Pipes Ltd"),
        )
        st.session_state.company_name = company_name

    with col2:
        promoter_names_str = st.text_input(
            "Promoter Names (comma-separated)",
            value=st.session_state.get("promoter_names", "Rajesh Kumar Agarwal, Sunita Agarwal"),
        )
        st.session_state.promoter_names = promoter_names_str

    industry = st.selectbox(
        "Industry Sector",
        ["Steel Manufacturing", "Textiles", "Pharmaceuticals", "IT Services",
         "Auto Components", "Chemicals", "FMCG", "Real Estate", "Construction",
         "Agriculture", "Food Processing", "Other"],
        index=0,
    )
    st.session_state.industry = industry

    # Run Research
    if st.button("🚀 Run Research Agent", use_container_width=True):
        promoter_list = [n.strip() for n in promoter_names_str.split(",") if n.strip()]

        with st.spinner("Running AI research agent — searching web, MCA21, eCourts..."):
            agent = ResearchAgent()
            result = agent.run_full_research(company_name, promoter_list, industry)
            st.session_state.research_result = result
            st.session_state.pillar_progress["Research Agent"] = 50
            st.rerun()

    # === DISPLAY RESULTS ===
    if st.session_state.research_result:
        result = st.session_state.research_result

        st.divider()
        st.markdown("### Research Findings")

        # Risk Score Gauges
        scores = result["scores"]
        g1, g2, g3 = st.columns(3)

        with g1:
            fig = render_risk_gauge(scores["promoter_risk_score"], "Promoter Risk")
            st.plotly_chart(fig, use_container_width=True)

        with g2:
            fig = render_risk_gauge(scores["legal_risk_score"], "Legal/Regulatory Risk")
            st.plotly_chart(fig, use_container_width=True)

        with g3:
            fig = render_risk_gauge(scores["sector_risk_score"], "Sector Risk")
            st.plotly_chart(fig, use_container_width=True)

        # Detailed tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "👤 Promoter Risk", "⚖️ Legal Risk", "🏭 Sector Risk",
            "🏛️ MCA21 Data", "📜 eCourts Data"
        ])

        with tab1:
            pr = result["promoter_risk"]
            st.markdown(f"**Score: {pr['score']}/10**")
            st.markdown(f"**Summary:** {pr.get('summary', 'N/A')}")

            if "individual_results" in pr:
                for indiv in pr["individual_results"]:
                    with st.expander(f"Promoter: {indiv.get('promoter_name', 'Unknown')}"):
                        st.markdown(f"**Score:** {indiv.get('score', 'N/A')}/10")
                        st.markdown(f"**Summary:** {indiv.get('summary', 'N/A')}")
                        st.markdown("**Risk Factors:**")
                        for rf in indiv.get("risk_factors", []):
                            st.markdown(f"- {rf}")
                        st.text_area(
                            "Raw Search Results",
                            value=indiv.get("raw_search_results", ""),
                            height=100,
                            key=f"pr_{indiv.get('promoter_name', '')}",
                            disabled=True,
                        )

        with tab2:
            lr = result["legal_risk"]
            st.markdown(f"**Score: {lr.get('score', 'N/A')}/10**")
            st.markdown(f"**Summary:** {lr.get('summary', 'N/A')}")
            st.markdown("**Risk Factors:**")
            for rf in lr.get("risk_factors", []):
                st.markdown(f"- {rf}")
            st.text_area(
                "Raw Search Results",
                value=lr.get("raw_search_results", ""),
                height=100,
                key="lr_raw",
                disabled=True,
            )

        with tab3:
            sr = result["sector_risk"]
            st.markdown(f"**Score: {sr.get('score', 'N/A')}/10**")
            st.markdown(f"**Summary:** {sr.get('summary', 'N/A')}")
            st.markdown("**Risk Factors:**")
            for rf in sr.get("risk_factors", []):
                st.markdown(f"- {rf}")
            st.text_area(
                "Raw Search Results",
                value=sr.get("raw_search_results", ""),
                height=100,
                key="sr_raw",
                disabled=True,
            )

        with tab4:
            mca = result["mca_data"]
            st.markdown("#### MCA21 Company Details")
            mca_display = {
                "Company Name": mca.get("company_name"),
                "CIN": mca.get("cin"),
                "Date of Incorporation": mca.get("date_of_incorporation"),
                "Company Age": f"{mca.get('company_age')} years",
                "Paid-up Capital": f"₹{mca.get('paid_up_capital')} Cr",
                "Status": mca.get("company_status"),
                "Charge Status": mca.get("charge_status"),
                "Unsatisfied Charges": mca.get("unsatisfied_charges"),
                "Total Charge Amount": f"₹{mca.get('total_charge_amount')} Cr",
                "Wilful Defaulter": "Yes" if mca.get("wilful_defaulter") else "No",
                "Annual Filing": mca.get("annual_filing_status"),
            }
            st.dataframe(
                pd.DataFrame(list(mca_display.items()), columns=["Field", "Value"]),
                use_container_width=True,
                hide_index=True,
            )

            st.markdown("**Directors:**")
            for d in mca.get("director_din_list", []):
                st.markdown(f"- {d['name']} (DIN: {d['din']}, {d['designation']})")

        with tab5:
            ec = result["ecourts_data"]
            st.markdown("#### eCourts Litigation Summary")
            st.metric("Total Cases", ec.get("num_cases", 0))
            st.metric("Total Disputed Amount", f"₹{ec.get('total_disputed_amount', 0)} Cr")

            if ec.get("case_details"):
                cases_df = pd.DataFrame(ec["case_details"])
                st.dataframe(cases_df, use_container_width=True, hide_index=True)

    # === QUALITATIVE INPUTS PORTAL ===
    st.divider()
    st.markdown("### Qualitative Assessment Portal")
    st.info("Enter observations from site visits, management meetings, and field verification.")

    qual = st.session_state.qualitative_data

    col1, col2 = st.columns(2)

    with col1:
        factory_observations = st.text_area(
            "Factory Visit Observations",
            value=qual.get("factory_observations",
                "Factory located in RIICO Industrial Area, Bhiwadi. Well-maintained facility with "
                "modern pipe manufacturing equipment. Two production lines operational. "
                "Inventory levels appear normal. Worker safety measures in place."),
            height=120,
        )

        management_notes = st.text_area(
            "Management Interview Notes",
            value=qual.get("management_notes",
                "Promoter Mr. Rajesh Agarwal has 20+ years of experience in steel pipe manufacturing. "
                "Clear vision for growth through government infrastructure projects. "
                "Second generation involved in operations. Transparent about financial challenges."),
            height=120,
        )

        management_cooperation = st.selectbox(
            "Management Cooperation Level",
            ["Excellent", "Good", "Average", "Poor"],
            index=["Excellent", "Good", "Average", "Poor"].index(
                qual.get("management_cooperation", "Good")
            ),
        )

    with col2:
        capacity_utilization = st.slider(
            "Capacity Utilization (%)",
            min_value=0,
            max_value=100,
            value=qual.get("capacity_utilization", 68),
        )

        collateral_verified = st.checkbox(
            "Collateral independently verified",
            value=qual.get("collateral_verified", True),
        )

        personal_guarantee = st.checkbox(
            "Promoter personal guarantee available",
            value=qual.get("personal_guarantee", True),
        )

        legal_cases_count = st.number_input(
            "Outstanding legal cases count",
            min_value=0,
            max_value=50,
            value=qual.get("legal_cases_count", 3),
        )

        promoter_contribution = st.number_input(
            "Promoter Contribution (%)",
            min_value=0,
            max_value=100,
            value=qual.get("promoter_contribution_pct", 35),
        )

    # Real-time score adjustment preview
    new_qual = {
        "factory_observations": factory_observations,
        "management_notes": management_notes,
        "management_cooperation": management_cooperation,
        "capacity_utilization": capacity_utilization,
        "collateral_verified": collateral_verified,
        "personal_guarantee": personal_guarantee,
        "legal_cases_count": legal_cases_count,
        "promoter_contribution_pct": promoter_contribution,
    }

    adjustments = compute_qualitative_adjustments(new_qual)

    st.markdown("### Real-Time Score Adjustment Preview")
    if adjustments:
        for desc, pts in adjustments.items():
            color = "🟢" if pts > 0 else "🔴"
            st.markdown(f"{color} **{desc}:** {pts:+d} points")
    else:
        st.markdown("🟢 No negative adjustments from qualitative inputs.")

    total_adj = sum(adjustments.values())
    st.markdown(f"**Net Qualitative Adjustment: {total_adj:+d} points**")

    if st.button("💾 Save Qualitative Data", use_container_width=True):
        st.session_state.qualitative_data = new_qual

        # Update financial_data with qualitative inputs
        if "financial_data" not in st.session_state:
            st.session_state.financial_data = {}
        st.session_state.financial_data["capacity_utilization"] = capacity_utilization
        st.session_state.financial_data["personal_guarantee"] = personal_guarantee

        # Store research scores in financial_data
        if st.session_state.research_result:
            scores = st.session_state.research_result["scores"]
            st.session_state.financial_data["promoter_risk_score"] = scores["promoter_risk_score"]
            st.session_state.financial_data["legal_risk_score"] = scores["legal_risk_score"]
            st.session_state.financial_data["sector_risk_score"] = scores["sector_risk_score"]

            mca = st.session_state.research_result.get("mca_data", {})
            st.session_state.financial_data["mca_charge_flag"] = 1 if mca.get("charge_status") == "unsatisfied" else 0
            st.session_state.financial_data["company_age"] = mca.get("company_age", 10)
            st.session_state.financial_data["total_charge_amount"] = mca.get("total_charge_amount", 0)
            st.session_state.financial_data["wilful_defaulter"] = mca.get("wilful_defaulter", False)

        st.session_state.pillar_progress["Research Agent"] = 100
        st.success("Qualitative data saved successfully!")
        st.rerun()


main()
