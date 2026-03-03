"""
Credit Scoring Engine for Intelli-Credit.
XGBoost-based credit scoring with SHAP explainability and Five Cs framework.
"""

import os
import json
import warnings
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import joblib
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

try:
    from imblearn.over_sampling import SMOTE
    SMOTE_AVAILABLE = True
except ImportError:
    SMOTE_AVAILABLE = False

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

warnings.filterwarnings("ignore", category=UserWarning)

FEATURE_NAMES = [
    "dscr",
    "debt_equity_ratio",
    "current_ratio",
    "pat_margin",
    "revenue_growth_3yr",
    "gst_bank_ratio",
    "iou_score",
    "promoter_risk_score",
    "legal_risk_score",
    "sector_risk_score",
    "collateral_coverage",
    "capacity_utilization",
    "mca_charge_flag",
    "company_age",
    "cibil_score",
]


def generate_synthetic_data(n_samples: int = 500, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic training data with realistic distributions
    for Indian mid-market corporates.
    """
    np.random.seed(seed)

    data = {
        "dscr": np.clip(np.random.normal(1.8, 0.7, n_samples), 0.3, 5.0),
        "debt_equity_ratio": np.clip(np.random.normal(1.5, 0.8, n_samples), 0.1, 6.0),
        "current_ratio": np.clip(np.random.normal(1.4, 0.5, n_samples), 0.3, 4.0),
        "pat_margin": np.clip(np.random.normal(0.08, 0.06, n_samples), -0.15, 0.30),
        "revenue_growth_3yr": np.clip(np.random.normal(0.12, 0.10, n_samples), -0.30, 0.50),
        "gst_bank_ratio": np.clip(np.random.normal(1.05, 0.15, n_samples), 0.5, 2.0),
        "iou_score": np.clip(np.random.normal(12, 10, n_samples), 0, 60),
        "promoter_risk_score": np.clip(np.random.normal(3.5, 2.0, n_samples), 0, 10).astype(int),
        "legal_risk_score": np.clip(np.random.normal(3.0, 2.0, n_samples), 0, 10).astype(int),
        "sector_risk_score": np.clip(np.random.normal(4.0, 2.0, n_samples), 0, 10).astype(int),
        "collateral_coverage": np.clip(np.random.normal(1.3, 0.4, n_samples), 0.3, 3.0),
        "capacity_utilization": np.clip(np.random.normal(65, 15, n_samples), 10, 100),
        "mca_charge_flag": np.random.binomial(1, 0.3, n_samples),
        "company_age": np.clip(np.random.normal(12, 6, n_samples), 1, 40).astype(int),
        "cibil_score": np.clip(np.random.normal(720, 60, n_samples), 300, 900).astype(int),
    }

    df = pd.DataFrame(data)

    # Generate target based on business logic
    score = np.zeros(n_samples)
    score += (df["dscr"] > 1.5).astype(float) * 15
    score += (df["dscr"] > 1.0).astype(float) * 10
    score += (df["debt_equity_ratio"] < 2.0).astype(float) * 10
    score += (df["current_ratio"] > 1.2).astype(float) * 8
    score += (df["pat_margin"] > 0.05).astype(float) * 8
    score += (df["revenue_growth_3yr"] > 0.10).astype(float) * 5
    score += (df["gst_bank_ratio"] < 1.2).astype(float) * 5
    score += (df["iou_score"] < 20).astype(float) * 5
    score += (df["promoter_risk_score"] < 5).astype(float) * 8
    score += (df["legal_risk_score"] < 5).astype(float) * 5
    score += (df["sector_risk_score"] < 5).astype(float) * 3
    score += (df["collateral_coverage"] > 1.0).astype(float) * 8
    score += (df["capacity_utilization"] > 50).astype(float) * 5
    score += (1 - df["mca_charge_flag"]).astype(float) * 3
    score += (df["company_age"] > 5).astype(float) * 5
    score += (df["cibil_score"] > 700).astype(float) * 10

    # Add noise
    score += np.random.normal(0, 5, n_samples)

    # Threshold for approval
    threshold = np.percentile(score, 35)
    df["target"] = (score > threshold).astype(int)

    return df


class CreditScorer:
    """XGBoost-based credit scoring engine with SHAP explainability."""

    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.explainer = None
        self.model_path = model_path or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "credit_model.pkl"
        )

        if os.path.exists(self.model_path):
            self.load_model()

    def train_model(self, save: bool = True) -> Dict:
        """Train XGBoost model on synthetic data."""
        df = generate_synthetic_data(500)
        X = df[FEATURE_NAMES]
        y = df["target"]

        # Apply SMOTE for class balance
        if SMOTE_AVAILABLE:
            smote = SMOTE(random_state=42)
            X_resampled, y_resampled = smote.fit_resample(X, y)
        else:
            X_resampled, y_resampled = X, y

        X_train, X_test, y_train, y_test = train_test_split(
            X_resampled, y_resampled, test_size=0.2, random_state=42
        )

        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            use_label_encoder=False,
            eval_metric="logloss",
        )

        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        if save:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)

        return {
            "accuracy": round(accuracy, 4),
            "report": classification_report(y_test, y_pred, output_dict=True),
            "model_path": self.model_path,
        }

    def load_model(self):
        """Load pre-trained model from disk."""
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            # Auto-train if model doesn't exist
            self.train_model()

    def compute_features(self, financial_data: Dict) -> pd.DataFrame:
        """Compute the 15 features from raw financial and research data."""
        revenue = financial_data.get("revenue", 100)
        ebitda = financial_data.get("ebitda", 15)
        pat = financial_data.get("pat", 8)
        total_debt = financial_data.get("total_debt", 50)
        net_worth = financial_data.get("net_worth", 40)
        current_assets = financial_data.get("current_assets", 60)
        current_liabilities = financial_data.get("current_liabilities", 45)
        interest_expense = financial_data.get("interest_expense", 5)
        principal_repayment = financial_data.get("principal_repayment", 3)
        revenue_3yr_ago = financial_data.get("revenue_3yr_ago", 70)
        collateral_value = financial_data.get("collateral_value", 30)
        loan_requested = financial_data.get("loan_requested", 25)

        # Compute derived features
        dscr = ebitda / max(interest_expense + principal_repayment, 0.01)
        debt_equity = total_debt / max(net_worth, 0.01)
        current_ratio = current_assets / max(current_liabilities, 0.01)
        pat_margin = pat / max(revenue, 0.01)

        if revenue_3yr_ago > 0 and revenue > 0:
            revenue_growth = (revenue / revenue_3yr_ago) ** (1 / 3) - 1
        else:
            revenue_growth = 0.0

        collateral_coverage = collateral_value / max(loan_requested, 0.01)

        features = {
            "dscr": round(dscr, 4),
            "debt_equity_ratio": round(debt_equity, 4),
            "current_ratio": round(current_ratio, 4),
            "pat_margin": round(pat_margin, 4),
            "revenue_growth_3yr": round(revenue_growth, 4),
            "gst_bank_ratio": financial_data.get("gst_bank_ratio", 1.05),
            "iou_score": financial_data.get("iou_score", 12.0),
            "promoter_risk_score": financial_data.get("promoter_risk_score", 3),
            "legal_risk_score": financial_data.get("legal_risk_score", 3),
            "sector_risk_score": financial_data.get("sector_risk_score", 4),
            "collateral_coverage": round(collateral_coverage, 4),
            "capacity_utilization": financial_data.get("capacity_utilization", 65),
            "mca_charge_flag": financial_data.get("mca_charge_flag", 0),
            "company_age": financial_data.get("company_age", 10),
            "cibil_score": financial_data.get("cibil_score", 720),
        }

        return pd.DataFrame([features])

    def compute_five_cs(self, features: Dict, qualitative: Dict = None) -> Dict:
        """
        Map features to Five Cs framework (0-100 each).
        """
        qual = qualitative or {}

        # Character (25%)
        promoter_risk = features.get("promoter_risk_score", 3)
        legal_risk = features.get("legal_risk_score", 3)
        mca_charge = features.get("mca_charge_flag", 0)
        cibil = features.get("cibil_score", 720)

        character = 100
        character -= promoter_risk * 5   # 0-50 deduction
        character -= legal_risk * 3      # 0-30 deduction
        character -= mca_charge * 10     # 10 deduction if unsatisfied charges
        if cibil < 700:
            character -= (700 - cibil) / 10  # Progressive deduction below 700
        character = max(0, min(100, character))

        # Qualitative adjustments for Character
        management = qual.get("management_cooperation", "Good")
        legal_cases = qual.get("legal_cases_count", 0)
        if management == "Poor":
            character = max(0, character - 20)
        elif management == "Average":
            character = max(0, character - 5)
        if legal_cases > 5:
            character = max(0, character - 15)
        elif legal_cases > 2:
            character = max(0, character - 5)

        # Capacity (30%)
        dscr = features.get("dscr", 1.5)
        pat_margin = features.get("pat_margin", 0.08)
        revenue_growth = features.get("revenue_growth_3yr", 0.10)
        capacity_util = features.get("capacity_utilization", 65)

        capacity = 50
        if dscr >= 2.0:
            capacity += 20
        elif dscr >= 1.5:
            capacity += 15
        elif dscr >= 1.0:
            capacity += 5
        else:
            capacity -= 20  # NPA risk

        capacity += min(15, pat_margin * 100)
        capacity += min(10, revenue_growth * 50)
        capacity += (capacity_util - 50) * 0.3

        # Qualitative: capacity_utilization < 50% → -15
        if capacity_util < 50:
            capacity -= 15

        capacity = max(0, min(100, capacity))

        # Capital (20%)
        debt_equity = features.get("debt_equity_ratio", 1.5)
        net_worth = features.get("net_worth", 40) if "net_worth" in features else 40
        promoter_contribution = qual.get("promoter_contribution_pct", 30)

        capital = 60
        if debt_equity < 1.0:
            capital += 20
        elif debt_equity < 2.0:
            capital += 10
        elif debt_equity > 3.0:
            capital -= 20
        elif debt_equity > 2.5:
            capital -= 10

        capital += min(15, promoter_contribution / 5)
        capital = max(0, min(100, capital))

        # Collateral (15%)
        collateral_coverage = features.get("collateral_coverage", 1.2)
        collateral_verified = qual.get("collateral_verified", False)
        personal_guarantee = qual.get("personal_guarantee", True)

        collateral = 40
        if collateral_coverage >= 1.5:
            collateral += 30
        elif collateral_coverage >= 1.0:
            collateral += 20
        elif collateral_coverage >= 0.7:
            collateral += 5
        else:
            collateral -= 10

        if collateral_verified:
            collateral += 10
        if personal_guarantee:
            collateral += 10
        else:
            collateral -= 10  # Missing personal guarantee

        collateral = max(0, min(100, collateral))

        # Conditions (10%)
        sector_risk = features.get("sector_risk_score", 4)

        conditions = 70
        conditions -= sector_risk * 4
        conditions = max(0, min(100, conditions))

        return {
            "Character": round(character, 1),
            "Capacity": round(capacity, 1),
            "Capital": round(capital, 1),
            "Collateral": round(collateral, 1),
            "Conditions": round(conditions, 1),
        }

    def compute_final_score(self, five_cs: Dict) -> float:
        """Weighted average of Five Cs scores."""
        weights = {
            "Character": 0.25,
            "Capacity": 0.30,
            "Capital": 0.20,
            "Collateral": 0.15,
            "Conditions": 0.10,
        }
        score = sum(five_cs[c] * weights[c] for c in weights)
        return round(score, 2)

    def get_decision(self, final_score: float) -> str:
        """Map final score to decision."""
        if final_score > 65:
            return "APPROVE"
        elif final_score >= 50:
            return "CONDITIONAL"
        else:
            return "REJECT"

    def compute_loan_limit(
        self,
        requested_amount: float,
        net_worth: float,
        ebitda: float,
        company_age: int,
    ) -> float:
        """Compute recommended loan limit."""
        limit = min(requested_amount, 4 * net_worth, 3 * ebitda)
        if company_age < 3:
            limit *= 0.70  # Reduce by 30% for young companies
        return round(limit, 2)

    def compute_interest_rate(
        self, final_score: float, base_rate: float = 9.0
    ) -> float:
        """Compute interest rate based on risk."""
        risk_premium = (100 - final_score) / 10
        risk_premium = max(2.0, min(5.0, risk_premium))
        return round(base_rate + risk_premium, 2)

    def predict(self, features_df: pd.DataFrame) -> Tuple[int, float]:
        """Predict approval using XGBoost model."""
        if self.model is None:
            self.train_model()

        prediction = self.model.predict(features_df[FEATURE_NAMES])[0]
        probability = self.model.predict_proba(features_df[FEATURE_NAMES])[0][1]
        return int(prediction), float(round(probability, 4))

    def get_shap_values(self, features_df: pd.DataFrame) -> Optional[object]:
        """Compute SHAP values for the given features."""
        if not SHAP_AVAILABLE or self.model is None:
            return None

        if self.explainer is None:
            self.explainer = shap.TreeExplainer(self.model)

        shap_values = self.explainer(features_df[FEATURE_NAMES])
        return shap_values

    def generate_shap_plots(
        self, features_df: pd.DataFrame, output_dir: str = "data"
    ) -> Dict[str, str]:
        """Generate SHAP waterfall and summary plots, return file paths."""
        paths = {}
        if not SHAP_AVAILABLE or self.model is None:
            return paths

        os.makedirs(output_dir, exist_ok=True)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        shap_values = self.get_shap_values(features_df)
        if shap_values is None:
            return paths

        # Waterfall plot for the specific application
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            shap.plots.waterfall(shap_values[0], show=False)
            waterfall_path = os.path.join(output_dir, "shap_waterfall.png")
            plt.savefig(waterfall_path, dpi=150, bbox_inches="tight")
            plt.close()
            paths["waterfall"] = waterfall_path
        except Exception:
            pass

        # Generate summary data for synthetic dataset
        try:
            synth_df = generate_synthetic_data(100)
            X_synth = synth_df[FEATURE_NAMES]
            synth_shap = self.explainer(X_synth)

            fig, ax = plt.subplots(figsize=(10, 6))
            shap.summary_plot(synth_shap.values, X_synth, show=False)
            summary_path = os.path.join(output_dir, "shap_summary.png")
            plt.savefig(summary_path, dpi=150, bbox_inches="tight")
            plt.close()
            paths["summary"] = summary_path
        except Exception:
            pass

        return paths

    def get_shap_text_rationale(
        self, features_df: pd.DataFrame, decision: str
    ) -> str:
        """Auto-generate text rationale from SHAP values."""
        if not SHAP_AVAILABLE or self.model is None:
            return self._fallback_rationale(features_df, decision)

        shap_values = self.get_shap_values(features_df)
        if shap_values is None:
            return self._fallback_rationale(features_df, decision)

        values = shap_values[0].values
        feature_names = FEATURE_NAMES

        # Sort by absolute SHAP value
        indices = np.argsort(np.abs(values))[::-1]

        positive = [(feature_names[i], values[i]) for i in indices if values[i] > 0][:3]
        negative = [(feature_names[i], values[i]) for i in indices if values[i] < 0][:3]

        rationale = f"{decision} because:\n\n"
        rationale += "Top positive factors:\n"
        for name, val in positive:
            rationale += f"  + {name}: SHAP contribution = {val:+.4f}\n"

        rationale += "\nTop negative factors:\n"
        for name, val in negative:
            rationale += f"  - {name}: SHAP contribution = {val:+.4f}\n"

        return rationale

    def _fallback_rationale(self, features_df: pd.DataFrame, decision: str) -> str:
        """Generate rationale without SHAP (rule-based)."""
        row = features_df.iloc[0]
        positives = []
        negatives = []

        if row["dscr"] >= 1.5:
            positives.append(f"Strong DSCR of {row['dscr']:.2f}")
        elif row["dscr"] < 1.0:
            negatives.append(f"Weak DSCR of {row['dscr']:.2f} (NPA risk)")

        if row["cibil_score"] >= 700:
            positives.append(f"Good CIBIL score of {int(row['cibil_score'])}")
        else:
            negatives.append(f"Low CIBIL score of {int(row['cibil_score'])}")

        if row["debt_equity_ratio"] < 2.0:
            positives.append(f"Healthy D/E ratio of {row['debt_equity_ratio']:.2f}")
        else:
            negatives.append(f"High D/E ratio of {row['debt_equity_ratio']:.2f}")

        if row["collateral_coverage"] >= 1.0:
            positives.append(f"Adequate collateral coverage of {row['collateral_coverage']:.2f}x")

        if row["promoter_risk_score"] >= 6:
            negatives.append(f"Elevated promoter risk score ({int(row['promoter_risk_score'])}/10)")

        if row["capacity_utilization"] < 50:
            negatives.append(f"Low capacity utilization ({row['capacity_utilization']:.0f}%)")

        rationale = f"{decision} because:\n\n"
        rationale += "Top positive factors:\n"
        for p in positives[:3]:
            rationale += f"  + {p}\n"
        rationale += "\nTop negative factors:\n"
        for n in negatives[:3]:
            rationale += f"  - {n}\n"

        return rationale

    def score_application(self, financial_data: Dict, qualitative: Dict = None) -> Dict:
        """
        End-to-end scoring: features → prediction → Five Cs → decision.
        Returns complete scoring result.
        """
        if self.model is None:
            self.train_model()

        features_df = self.compute_features(financial_data)
        prediction, probability = self.predict(features_df)
        five_cs = self.compute_five_cs(features_df.iloc[0].to_dict(), qualitative)
        final_score = self.compute_final_score(five_cs)
        decision = self.get_decision(final_score)

        loan_requested = financial_data.get("loan_requested", 25)
        net_worth = financial_data.get("net_worth", 40)
        ebitda = financial_data.get("ebitda", 15)
        company_age = financial_data.get("company_age", 10)

        loan_limit = self.compute_loan_limit(loan_requested, net_worth, ebitda, company_age)
        interest_rate = self.compute_interest_rate(final_score)

        rationale = self.get_shap_text_rationale(features_df, decision)

        # Apply India-specific rules
        india_flags = self._apply_india_rules(features_df.iloc[0].to_dict(), financial_data)

        return {
            "features": features_df.iloc[0].to_dict(),
            "xgb_prediction": prediction,
            "xgb_probability": probability,
            "five_cs": five_cs,
            "final_score": final_score,
            "decision": decision,
            "loan_limit": loan_limit,
            "interest_rate": interest_rate,
            "rationale": rationale,
            "india_flags": india_flags,
        }

    def _apply_india_rules(self, features: Dict, raw_data: Dict) -> List[Dict]:
        """Apply India-specific hard-coded business rules."""
        flags = []

        # Rule 1: GSTR-2A vs 3B mismatch > 20%
        if features.get("iou_score", 0) > 20:
            flags.append({
                "rule": "GSTR-2A vs 3B Mismatch",
                "severity": "HIGH",
                "detail": f"ITC mismatch of {features['iou_score']:.1f}% exceeds 20% threshold. Potential ITC fraud.",
            })

        # Rule 2: Bank credit < 70% of GSTR-3B
        if features.get("gst_bank_ratio", 1.0) > 1.43:  # 1/0.7
            flags.append({
                "rule": "Bank Credit Shortfall",
                "severity": "MEDIUM",
                "detail": "Bank credits significantly below declared GST turnover.",
            })

        # Rule 3: NPA threshold (DSCR < 1.0)
        if features.get("dscr", 1.5) < 1.0:
            flags.append({
                "rule": "Potential NPA",
                "severity": "HIGH",
                "detail": f"DSCR of {features['dscr']:.2f} is below 1.0. Potential NPA per RBI 90-day rule.",
            })

        # Rule 4: Wilful defaulter check
        if raw_data.get("wilful_defaulter", False):
            flags.append({
                "rule": "Wilful Defaulter",
                "severity": "HIGH",
                "detail": "Company/promoter flagged as wilful defaulter in MCA records.",
            })

        # Rule 5: CIBIL < 700
        if features.get("cibil_score", 720) < 700:
            flags.append({
                "rule": "Low CIBIL Score",
                "severity": "HIGH",
                "detail": f"Commercial CIBIL score of {features['cibil_score']} is below 700 threshold.",
            })

        # Rule 6: Missing personal guarantee
        if not raw_data.get("personal_guarantee", True):
            flags.append({
                "rule": "No Personal Guarantee",
                "severity": "MEDIUM",
                "detail": "Promoter personal guarantee is missing. -10 pts on Collateral.",
            })

        # Rule 7: MCA unsatisfied charge > loan amount
        total_charge = raw_data.get("total_charge_amount", 0)
        loan_req = raw_data.get("loan_requested", 25)
        if features.get("mca_charge_flag", 0) == 1 and total_charge > loan_req:
            flags.append({
                "rule": "Excessive Unsatisfied Charges",
                "severity": "HIGH",
                "detail": f"MCA unsatisfied charges (₹{total_charge} Cr) exceed loan amount (₹{loan_req} Cr).",
            })

        # Rule 8: Company age < 3 years
        if features.get("company_age", 10) < 3:
            flags.append({
                "rule": "Young Company",
                "severity": "MEDIUM",
                "detail": f"Company age ({features['company_age']} years) is below 3 years. Loan limit reduced by 30%.",
            })

        return flags
