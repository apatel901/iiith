"""
GST Analyzer Module for Intelli-Credit.
Cross-checks GSTR-3B data with bank statements to detect revenue inflation,
ITC fraud, and circular trading patterns.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import timedelta


class GSTAnalyzer:
    """Analyzes GST returns vs bank statements to detect financial red flags."""

    def __init__(self):
        self.risk_flags: List[Dict] = []

    def load_gst_data(self, gst_csv_path_or_df) -> pd.DataFrame:
        """Load GSTR-3B data from CSV or DataFrame."""
        if isinstance(gst_csv_path_or_df, pd.DataFrame):
            df = gst_csv_path_or_df.copy()
        else:
            df = pd.read_csv(gst_csv_path_or_df)

        required = ["month", "declared_turnover", "itc_claimed"]
        for col in required:
            if col not in df.columns:
                raise ValueError(f"GST data missing required column: {col}")

        # Parse month — try ISO format first (YYYY-MM-DD), then mixed
        try:
            df["month"] = pd.to_datetime(df["month"], format="%Y-%m-%d")
        except (ValueError, TypeError):
            df["month"] = pd.to_datetime(df["month"], format="mixed", dayfirst=False)
        # Normalize to first day of month for consistent matching
        df["month"] = df["month"].dt.to_period("M").dt.to_timestamp()
        df["declared_turnover"] = pd.to_numeric(df["declared_turnover"], errors="coerce").fillna(0)
        df["itc_claimed"] = pd.to_numeric(df["itc_claimed"], errors="coerce").fillna(0)
        return df.sort_values("month").reset_index(drop=True)

    def load_bank_data(self, bank_csv_path_or_df) -> pd.DataFrame:
        """Load bank statement data from CSV or DataFrame."""
        if isinstance(bank_csv_path_or_df, pd.DataFrame):
            df = bank_csv_path_or_df.copy()
        else:
            df = pd.read_csv(bank_csv_path_or_df)

        required = ["date", "credit_amount", "debit_amount", "narration"]
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Bank data missing required column: {col}")

        # Parse dates — try ISO format first (YYYY-MM-DD), then mixed
        try:
            df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
        except (ValueError, TypeError):
            df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=False)
        df["credit_amount"] = pd.to_numeric(df["credit_amount"], errors="coerce").fillna(0)
        df["debit_amount"] = pd.to_numeric(df["debit_amount"], errors="coerce").fillna(0)
        df["narration"] = df["narration"].astype(str)
        return df.sort_values("date").reset_index(drop=True)

    def aggregate_bank_credits_monthly(self, bank_df: pd.DataFrame) -> pd.DataFrame:
        """Aggregate bank credits by month."""
        bank_df = bank_df.copy()
        bank_df["month"] = bank_df["date"].dt.to_period("M").dt.to_timestamp()
        monthly = bank_df.groupby("month").agg(
            monthly_bank_credits=("credit_amount", "sum"),
            monthly_bank_debits=("debit_amount", "sum"),
            transaction_count=("credit_amount", "count"),
        ).reset_index()
        return monthly

    def check_revenue_inflation(
        self, gst_df: pd.DataFrame, bank_monthly: pd.DataFrame
    ) -> List[Dict]:
        """
        Flag if declared GST turnover > bank credits * 1.2.
        This indicates potential revenue inflation.
        """
        flags = []
        merged = pd.merge(
            gst_df, bank_monthly, on="month", how="inner"
        )

        for _, row in merged.iterrows():
            if row["monthly_bank_credits"] > 0:
                ratio = row["declared_turnover"] / row["monthly_bank_credits"]
                if ratio > 1.2:
                    severity = "HIGH" if ratio > 1.5 else "MEDIUM"
                    flags.append({
                        "type": "REVENUE_INFLATION",
                        "month": row["month"].strftime("%Y-%m"),
                        "severity": severity,
                        "declared_turnover": round(row["declared_turnover"], 2),
                        "bank_credits": round(row["monthly_bank_credits"], 2),
                        "ratio": round(ratio, 2),
                        "explanation": (
                            f"GST declared turnover (₹{row['declared_turnover']:,.0f}) "
                            f"exceeds bank credits (₹{row['monthly_bank_credits']:,.0f}) "
                            f"by {(ratio - 1) * 100:.0f}% in {row['month'].strftime('%b %Y')}. "
                            f"Possible revenue inflation."
                        ),
                    })

        return flags

    def check_bank_credit_shortfall(
        self, gst_df: pd.DataFrame, bank_monthly: pd.DataFrame
    ) -> List[Dict]:
        """
        Flag if bank credits < 70% of GSTR-3B declared turnover.
        India-specific rule.
        """
        flags = []
        merged = pd.merge(
            gst_df, bank_monthly, on="month", how="inner"
        )

        for _, row in merged.iterrows():
            if row["declared_turnover"] > 0:
                ratio = row["monthly_bank_credits"] / row["declared_turnover"]
                if ratio < 0.7:
                    flags.append({
                        "type": "BANK_CREDIT_SHORTFALL",
                        "month": row["month"].strftime("%Y-%m"),
                        "severity": "MEDIUM",
                        "declared_turnover": round(row["declared_turnover"], 2),
                        "bank_credits": round(row["monthly_bank_credits"], 2),
                        "ratio": round(ratio, 2),
                        "explanation": (
                            f"Bank credits (₹{row['monthly_bank_credits']:,.0f}) are only "
                            f"{ratio * 100:.0f}% of declared GSTR-3B turnover "
                            f"(₹{row['declared_turnover']:,.0f}) in {row['month'].strftime('%b %Y')}. "
                            f"Below 70% threshold."
                        ),
                    })

        return flags

    def check_itc_mismatch(
        self, gst_df: pd.DataFrame, itc_available_col: str = "itc_available"
    ) -> List[Dict]:
        """
        Flag if ITC claimed > ITC available by >20%.
        GSTR-2A vs 3B mismatch — HIGH risk (potential ITC fraud).
        """
        flags = []
        if itc_available_col not in gst_df.columns:
            # If ITC available column not present, simulate with 85% of claimed
            gst_df = gst_df.copy()
            gst_df[itc_available_col] = gst_df["itc_claimed"] * 0.85

        for _, row in gst_df.iterrows():
            if row[itc_available_col] > 0:
                mismatch_pct = (
                    (row["itc_claimed"] - row[itc_available_col])
                    / row[itc_available_col]
                ) * 100
                if mismatch_pct > 20:
                    flags.append({
                        "type": "ITC_MISMATCH",
                        "month": row["month"].strftime("%Y-%m"),
                        "severity": "HIGH",
                        "itc_claimed": round(row["itc_claimed"], 2),
                        "itc_available": round(row[itc_available_col], 2),
                        "mismatch_pct": round(mismatch_pct, 1),
                        "explanation": (
                            f"ITC claimed (₹{row['itc_claimed']:,.0f}) exceeds ITC available "
                            f"(₹{row[itc_available_col]:,.0f}) by {mismatch_pct:.1f}% "
                            f"in {row['month'].strftime('%b %Y')}. "
                            f"Exceeds 20% threshold — potential ITC fraud (GSTR-2A vs 3B mismatch)."
                        ),
                    })

        return flags

    def detect_circular_trading(
        self, bank_df: pd.DataFrame, window_hours: int = 72
    ) -> List[Dict]:
        """
        Detect circular trading: same narration amounts credited and debited
        within 72 hours.
        """
        flags = []
        bank_df = bank_df.copy()
        bank_df = bank_df.sort_values("date").reset_index(drop=True)

        credits = bank_df[bank_df["credit_amount"] > 0].copy()
        debits = bank_df[bank_df["debit_amount"] > 0].copy()

        circular_pairs = []

        for _, credit_row in credits.iterrows():
            amount = credit_row["credit_amount"]
            narration = credit_row["narration"].lower().strip()
            credit_date = credit_row["date"]

            if len(narration) < 5:
                continue

            # Find matching debits with same amount and similar narration within window
            matching = debits[
                (abs(debits["debit_amount"] - amount) < 1.0)
                & (abs((debits["date"] - credit_date).dt.total_seconds()) <= window_hours * 3600)
                & (debits["narration"].str.lower().str.strip() == narration)
            ]

            for _, debit_row in matching.iterrows():
                circular_pairs.append({
                    "credit_date": credit_date.strftime("%Y-%m-%d"),
                    "debit_date": debit_row["date"].strftime("%Y-%m-%d"),
                    "amount": round(amount, 2),
                    "narration": credit_row["narration"],
                })

        if circular_pairs:
            total_circular = sum(p["amount"] for p in circular_pairs)
            severity = "HIGH" if len(circular_pairs) > 3 else "MEDIUM"
            flags.append({
                "type": "CIRCULAR_TRADING",
                "severity": severity,
                "num_pairs": len(circular_pairs),
                "total_amount": round(total_circular, 2),
                "pairs": circular_pairs[:10],  # Limit to 10 for display
                "explanation": (
                    f"Detected {len(circular_pairs)} potential circular trading pattern(s). "
                    f"Total amount involved: ₹{total_circular:,.0f}. "
                    f"Same amounts credited and debited with identical narrations "
                    f"within {window_hours}-hour window."
                ),
            })

        return flags

    def compute_gst_bank_ratio(
        self, gst_df: pd.DataFrame, bank_monthly: pd.DataFrame
    ) -> float:
        """Compute average GST turnover / bank credits ratio."""
        merged = pd.merge(gst_df, bank_monthly, on="month", how="inner")
        if merged.empty or merged["monthly_bank_credits"].sum() == 0:
            return 1.0
        return round(
            merged["declared_turnover"].mean() / merged["monthly_bank_credits"].mean(), 4
        )

    def compute_itc_mismatch_pct(self, gst_df: pd.DataFrame) -> float:
        """Compute overall ITC mismatch percentage."""
        if "itc_available" not in gst_df.columns:
            gst_df = gst_df.copy()
            gst_df["itc_available"] = gst_df["itc_claimed"] * 0.85

        total_claimed = gst_df["itc_claimed"].sum()
        total_available = gst_df["itc_available"].sum()
        if total_available == 0:
            return 0.0
        return round(((total_claimed - total_available) / total_available) * 100, 2)

    def analyze(
        self, gst_data, bank_data
    ) -> Dict:
        """
        Run full GST vs bank statement analysis.
        Returns dict with risk_flags list and summary metrics.
        """
        self.risk_flags = []

        gst_df = self.load_gst_data(gst_data)
        bank_df = self.load_bank_data(bank_data)
        bank_monthly = self.aggregate_bank_credits_monthly(bank_df)

        # Run all checks
        self.risk_flags.extend(self.check_revenue_inflation(gst_df, bank_monthly))
        self.risk_flags.extend(self.check_bank_credit_shortfall(gst_df, bank_monthly))
        self.risk_flags.extend(self.check_itc_mismatch(gst_df))
        self.risk_flags.extend(self.detect_circular_trading(bank_df))

        # Compute summary metrics
        gst_bank_ratio = self.compute_gst_bank_ratio(gst_df, bank_monthly)
        itc_mismatch = self.compute_itc_mismatch_pct(gst_df)

        # Overall severity
        severities = [f["severity"] for f in self.risk_flags]
        if "HIGH" in severities:
            overall_severity = "HIGH"
        elif "MEDIUM" in severities:
            overall_severity = "MEDIUM"
        elif severities:
            overall_severity = "LOW"
        else:
            overall_severity = "LOW"

        # Circular trading score (0-100, higher = more risk)
        circular_flags = [f for f in self.risk_flags if f["type"] == "CIRCULAR_TRADING"]
        circular_risk_score = 0
        if circular_flags:
            num_pairs = circular_flags[0].get("num_pairs", 0)
            circular_risk_score = min(100, num_pairs * 20)

        return {
            "risk_flags": self.risk_flags,
            "gst_bank_ratio": gst_bank_ratio,
            "itc_mismatch_pct": itc_mismatch,
            "overall_severity": overall_severity,
            "circular_risk_score": circular_risk_score,
            "num_flags": len(self.risk_flags),
            "high_flags": severities.count("HIGH"),
            "medium_flags": severities.count("MEDIUM"),
            "monthly_comparison": pd.merge(
                gst_df[["month", "declared_turnover", "itc_claimed"]],
                bank_monthly[["month", "monthly_bank_credits"]],
                on="month",
                how="outer",
            ).to_dict("records"),
        }
