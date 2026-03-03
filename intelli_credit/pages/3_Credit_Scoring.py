"""
Page 3: Credit Scoring
Five Cs dashboard, XGBoost scoring, and SHAP explainability.
"""

import os
import sys

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.credit_scorer import CreditScorer, FEATURE_NAMES


def render_five_cs_gauges(five_cs: dict):
    """Render Five Cs as gauge charts."""
    colors_map = {
        "Character": "#8b5cf6",
        "Capacity": "#38bdf8",
        "Capital": "#22c55e",
        "Collateral": "#f59e0b",
        "Conditions": "#ec4899",
    }
    weights = {
        "Character": "25%",
        "Capacity": "30%",
        "Capital": "20%",
        "Collateral": "15%",
        "Conditions": "10%",
    }

    cols = st.columns(5)
    for i, (name, score) in enumerate(five_cs.items()):
        with cols[i]:
            color = colors_map.get(name, "#38bdf8")
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                domain={"x": [0, 1], "y": [0, 1]},
                title={
                    "text": f"{name}<br><span style='font-size:0.7em;color:#94a3b8'>Weight: {weights.get(name, '')}</span>",
                    "font": {"size": 13, "color": "#e2e8f0"},
                },
                number={"suffix": "/100", "font": {"size": 18, "color": color}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#64748b", "dtick": 25},
                    "bar": {"color": color},
                    "bgcolor": "#1e293b",
                    "steps": [
                        {"range": [0, 50], "color": "#1c1917"},
                        {"range": [50, 65], "color": "#292524"},
                        {"range": [65, 100], "color": "#1a2e05"},
                    ],
                },
            ))
            fig.update_layout(
                paper_bgcolor="#0f172a",
                font={"color": "#e2e8f0"},
                height=220,
                margin=dict(t=80, b=10, l=20, r=20),
            )
            st.plotly_chart(fig, use_container_width=True)


def render_shap_waterfall_plotly(features: dict, scorer: CreditScorer):
    """Render SHAP waterfall chart using plotly (works without matplotlib)."""
    try:
        features_df = pd.DataFrame([features])
        for col in FEATURE_NAMES:
            if col not in features_df.columns:
                features_df[col] = 0

        shap_values = scorer.get_shap_values(features_df[FEATURE_NAMES])
        if shap_values is None:
            return None

        values = shap_values[0].values
        base = shap_values[0].base_values
        if hasattr(base, '__len__'):
            base = float(base[0]) if len(base) > 0 else float(base)
        else:
            base = float(base)

        # Sort by absolute value
        indices = np.argsort(np.abs(values))
        sorted_names = [FEATURE_NAMES[i] for i in indices]
        sorted_values = [values[i] for i in indices]

        # Take top 10
        sorted_names = sorted_names[-10:]
        sorted_values = sorted_values[-10:]

        colors = ["#22c55e" if v > 0 else "#ef4444" for v in sorted_values]

        fig = go.Figure(go.Bar(
            x=sorted_values,
            y=sorted_names,
            orientation="h",
            marker_color=colors,
            text=[f"{v:+.4f}" for v in sorted_values],
            textposition="outside",
        ))

        fig.update_layout(
            title=f"SHAP Feature Contributions (base value: {base:.4f})",
            xaxis_title="SHAP Value",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#1e293b",
            font={"color": "#e2e8f0"},
            height=400,
            margin=dict(l=150),
        )

        return fig
    except Exception:
        return None


def render_feature_importance_plotly(scorer: CreditScorer):
    """Render global feature importance bar chart."""
    if scorer.model is None:
        return None

    try:
        importances = scorer.model.feature_importances_
        sorted_idx = np.argsort(importances)
        sorted_names = [FEATURE_NAMES[i] for i in sorted_idx]
        sorted_vals = [importances[i] for i in sorted_idx]

        fig = go.Figure(go.Bar(
            x=sorted_vals,
            y=sorted_names,
            orientation="h",
            marker_color="#38bdf8",
        ))

        fig.update_layout(
            title="Global Feature Importance (XGBoost)",
            xaxis_title="Importance",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#1e293b",
            font={"color": "#e2e8f0"},
            height=400,
            margin=dict(l=150),
        )

        return fig
    except Exception:
        return None


def main():
    st.set_page_config(page_title="Credit Scoring | Intelli-Credit", page_icon="📊", layout="wide")

    st.markdown(
        """
        <style>
        .stApp { background-color: #0f172a; }
        h1, h2, h3 { color: #e2e8f0; }
        .approve-badge {
            background-color: #22c55e; color: white;
            padding: 0.5rem 2rem; border-radius: 0.5rem;
            font-size: 1.5rem; font-weight: bold; text-align: center;
        }
        .conditional-badge {
            background-color: #eab308; color: black;
            padding: 0.5rem 2rem; border-radius: 0.5rem;
            font-size: 1.5rem; font-weight: bold; text-align: center;
        }
        .reject-badge {
            background-color: #ef4444; color: white;
            padding: 0.5rem 2rem; border-radius: 0.5rem;
            font-size: 1.5rem; font-weight: bold; text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("# 📊 Credit Scoring Engine")
    st.markdown("Five Cs assessment with XGBoost scoring and SHAP explainability.")
    st.divider()

    if "scoring_result" not in st.session_state:
        st.session_state.scoring_result = None
    if "pillar_progress" not in st.session_state:
        st.session_state.pillar_progress = {
            "Data Ingestor": 0, "Research Agent": 0,
            "Credit Scoring": 0, "CAM Generator": 0,
        }

    # Check if financial data is available
    financial_data = st.session_state.get("financial_data", {})

    if not financial_data:
        st.warning(
            "No financial data found. Please complete the Data Ingestor step first, "
            "or click below to load sample data."
        )
        if st.button("Load Sample Data & Score", use_container_width=True):
            # Load defaults
            financial_data = {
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
            st.session_state.financial_data = financial_data
            st.rerun()
        return

    # Run scoring button
    if st.button("🚀 Run Credit Scoring Engine", use_container_width=True):
        with st.spinner("Training model & computing credit scores..."):
            scorer = CreditScorer()
            qualitative = st.session_state.get("qualitative_data", {})
            result = scorer.score_application(financial_data, qualitative)
            st.session_state.scoring_result = result
            st.session_state.five_cs = result["five_cs"]
            st.session_state.pillar_progress["Credit Scoring"] = 100
            st.rerun()

    # Display results
    if st.session_state.scoring_result:
        result = st.session_state.scoring_result

        # Decision Badge
        decision = result["decision"]
        badge_class = {
            "APPROVE": "approve-badge",
            "CONDITIONAL": "conditional-badge",
            "REJECT": "reject-badge",
        }.get(decision, "conditional-badge")

        st.markdown(
            f'<div class="{badge_class}" style="margin: 1rem 0;">{decision}</div>',
            unsafe_allow_html=True,
        )

        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Final Score", f"{result['final_score']}/100")
        with col2:
            st.metric("Recommended Loan", f"₹{result['loan_limit']} Cr")
        with col3:
            st.metric("Interest Rate", f"{result['interest_rate']}% p.a.")
        with col4:
            st.metric("XGBoost Probability", f"{result['xgb_probability']:.1%}")

        st.divider()

        # Five Cs Dashboard
        st.markdown("### Five Cs Assessment")
        render_five_cs_gauges(result["five_cs"])

        # Weighted score breakdown
        st.markdown("#### Score Breakdown")
        weights = {"Character": 0.25, "Capacity": 0.30, "Capital": 0.20, "Collateral": 0.15, "Conditions": 0.10}
        breakdown_data = []
        for c_name, score in result["five_cs"].items():
            w = weights[c_name]
            breakdown_data.append({
                "Category": c_name,
                "Score": f"{score}/100",
                "Weight": f"{w*100:.0f}%",
                "Weighted": f"{score * w:.1f}",
            })
        breakdown_data.append({
            "Category": "TOTAL",
            "Score": "",
            "Weight": "100%",
            "Weighted": f"{result['final_score']:.1f}",
        })
        st.dataframe(pd.DataFrame(breakdown_data), use_container_width=True, hide_index=True)

        st.divider()

        # SHAP Explainability
        st.markdown("### SHAP Explainability")

        tab1, tab2, tab3 = st.tabs(["🌊 SHAP Waterfall", "📊 Feature Importance", "📝 Rationale"])

        scorer = CreditScorer()

        with tab1:
            fig = render_shap_waterfall_plotly(result["features"], scorer)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("SHAP waterfall chart unavailable. Ensure shap package is installed.")

        with tab2:
            fig = render_feature_importance_plotly(scorer)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

            # Feature values table
            st.markdown("#### Feature Values")
            feature_df = pd.DataFrame([result["features"]])
            st.dataframe(feature_df.T.rename(columns={0: "Value"}), use_container_width=True)

        with tab3:
            st.markdown("#### AI-Generated Decision Rationale")
            st.code(result["rationale"], language=None)

        # India-Specific Flags
        if result.get("india_flags"):
            st.divider()
            st.markdown("### India-Specific Regulatory Flags")

            for flag in result["india_flags"]:
                severity = flag["severity"]
                emoji = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(severity, "⚪")
                st.markdown(
                    f"{emoji} **{severity}** — {flag['rule']}: {flag['detail']}"
                )


main()
