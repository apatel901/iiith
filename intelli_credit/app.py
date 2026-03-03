"""
Intelli-Credit | AI-Powered Corporate Credit Appraisal Engine
Main Streamlit Application Entry Point
"""

import os
import sys
import streamlit as st

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        # Data Ingestor state
        "extracted_data": None,
        "raw_text": None,
        "gst_analysis": None,
        "gst_df": None,
        "bank_df": None,
        "financial_data": {},
        # Research Agent state
        "research_result": None,
        "qualitative_data": {},
        "company_name": "Rajasthan Steel Pipes Ltd",
        "promoter_names": "Rajesh Kumar Agarwal, Sunita Agarwal",
        "industry": "Steel Manufacturing",
        # Credit Scoring state
        "scoring_result": None,
        "five_cs": None,
        # CAM state
        "cam_generated": False,
        # Progress tracking
        "pillar_progress": {
            "Data Ingestor": 0,
            "Research Agent": 0,
            "Credit Scoring": 0,
            "CAM Generator": 0,
        },
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar():
    """Render sidebar with navigation and progress tracker."""
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align: center; padding: 1rem 0;">
                <h1 style="color: #38bdf8; font-size: 1.5rem; margin-bottom: 0;">
                    Intelli-Credit
                </h1>
                <p style="color: #94a3b8; font-size: 0.8rem; margin-top: 0.2rem;">
                    AI Credit Appraisal Engine
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # Progress Tracker
        st.markdown("### Pipeline Progress")

        pillars = st.session_state.get("pillar_progress", {})
        total = 0
        for name, pct in pillars.items():
            icon = {
                "Data Ingestor": "📄",
                "Research Agent": "🔍",
                "Credit Scoring": "📊",
                "CAM Generator": "📋",
            }.get(name, "⚙️")

            color = "#22c55e" if pct == 100 else "#eab308" if pct > 0 else "#64748b"
            st.markdown(
                f"<div style='margin-bottom: 0.3rem;'>"
                f"<span>{icon} {name}</span>"
                f"<span style='float: right; color: {color};'>{pct}%</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.progress(pct / 100)
            total += pct

        overall = total / max(len(pillars), 1)
        st.divider()
        st.markdown(f"**Overall Progress: {overall:.0f}%**")
        st.progress(overall / 100)

        st.divider()

        # Environment Status
        st.markdown("### Configuration")
        openai_key = os.getenv("OPENAI_API_KEY", "")
        serp_key = os.getenv("SERPAPI_API_KEY", "")

        st.markdown(
            f"OpenAI API: {'✅ Set' if openai_key else '⚠️ Not set'}  \n"
            f"SerpAPI: {'✅ Set' if serp_key else '⚠️ Mock mode'}"
        )

        if not openai_key:
            st.info(
                "Set OPENAI_API_KEY env var to enable LLM features. "
                "App works with mock/rule-based extraction without it."
            )


def main():
    """Main application entry point."""
    st.set_page_config(
        page_title="Intelli-Credit | AI Credit Appraisal",
        page_icon="🏦",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Custom CSS for dark theme with blue accents
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0f172a;
        }
        .main .block-container {
            padding-top: 2rem;
        }
        h1, h2, h3 {
            color: #e2e8f0;
        }
        .stMetric {
            background-color: #1e293b;
            padding: 1rem;
            border-radius: 0.5rem;
            border: 1px solid #334155;
        }
        div[data-testid="stMetricValue"] {
            color: #38bdf8;
        }
        .stProgress > div > div > div {
            background-color: #38bdf8;
        }
        .css-1d391kg {
            background-color: #1e293b;
        }
        div[data-testid="stSidebar"] {
            background-color: #1e293b;
        }
        .approve-badge {
            background-color: #22c55e;
            color: white;
            padding: 0.5rem 2rem;
            border-radius: 0.5rem;
            font-size: 1.5rem;
            font-weight: bold;
            text-align: center;
        }
        .conditional-badge {
            background-color: #eab308;
            color: black;
            padding: 0.5rem 2rem;
            border-radius: 0.5rem;
            font-size: 1.5rem;
            font-weight: bold;
            text-align: center;
        }
        .reject-badge {
            background-color: #ef4444;
            color: white;
            padding: 0.5rem 2rem;
            border-radius: 0.5rem;
            font-size: 1.5rem;
            font-weight: bold;
            text-align: center;
        }
        .risk-high {
            color: #ef4444;
            font-weight: bold;
        }
        .risk-medium {
            color: #eab308;
            font-weight: bold;
        }
        .risk-low {
            color: #22c55e;
            font-weight: bold;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    init_session_state()
    render_sidebar()

    # Main page content
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="color: #38bdf8; font-size: 2.5rem;">
                🏦 Intelli-Credit
            </h1>
            <h3 style="color: #94a3b8; font-weight: normal;">
                AI-Powered Corporate Credit Appraisal Engine for Indian Mid-Sized Lending
            </h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Dashboard Overview
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #1e293b, #0f172a);
                        padding: 1.5rem; border-radius: 0.75rem;
                        border: 1px solid #334155; text-align: center;">
                <h2 style="color: #38bdf8; margin: 0;">📄</h2>
                <h4 style="color: #e2e8f0; margin: 0.5rem 0 0.25rem;">Data Ingestor</h4>
                <p style="color: #94a3b8; font-size: 0.8rem; margin: 0;">
                    Upload & parse financial documents, GST returns, bank statements
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #1e293b, #0f172a);
                        padding: 1.5rem; border-radius: 0.75rem;
                        border: 1px solid #334155; text-align: center;">
                <h2 style="color: #38bdf8; margin: 0;">🔍</h2>
                <h4 style="color: #e2e8f0; margin: 0.5rem 0 0.25rem;">Research Agent</h4>
                <p style="color: #94a3b8; font-size: 0.8rem; margin: 0;">
                    AI-powered web research on company, promoters & sector risks
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #1e293b, #0f172a);
                        padding: 1.5rem; border-radius: 0.75rem;
                        border: 1px solid #334155; text-align: center;">
                <h2 style="color: #38bdf8; margin: 0;">📊</h2>
                <h4 style="color: #e2e8f0; margin: 0.5rem 0 0.25rem;">Credit Scoring</h4>
                <p style="color: #94a3b8; font-size: 0.8rem; margin: 0;">
                    Five Cs dashboard, XGBoost scoring & SHAP explainability
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #1e293b, #0f172a);
                        padding: 1.5rem; border-radius: 0.75rem;
                        border: 1px solid #334155; text-align: center;">
                <h2 style="color: #38bdf8; margin: 0;">📋</h2>
                <h4 style="color: #e2e8f0; margin: 0.5rem 0 0.25rem;">CAM Generator</h4>
                <p style="color: #94a3b8; font-size: 0.8rem; margin: 0;">
                    Generate Credit Appraisal Memo in Word & PDF format
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    # Quick Start
    st.markdown("### Quick Start")
    st.markdown(
        """
        1. **Data Ingestor** — Upload annual reports, financial statements,
           GST returns (GSTR-3B), and bank statements
        2. **Research Agent** — Run AI-powered web research on the company
           and promoters; add qualitative observations
        3. **Credit Scoring** — View the Five Cs assessment, SHAP-based
           explainability, and AI recommendation
        4. **CAM Generator** — Generate and download the Credit Appraisal
           Memorandum in Word or PDF

        Navigate using the sidebar pages to begin the credit appraisal process.
        """
    )

    # Sample Company Info
    st.divider()
    st.markdown("### Sample Company: Rajasthan Steel Pipes Ltd")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Loan Requested", "₹25 Cr")
        st.metric("Industry", "Steel Manufacturing")
    with c2:
        st.metric("Revenue (FY25)", "₹112 Cr")
        st.metric("EBITDA (FY25)", "₹15.2 Cr")
    with c3:
        st.metric("Net Worth", "₹41 Cr")
        st.metric("Company Age", "13 Years")


if __name__ == "__main__":
    main()
