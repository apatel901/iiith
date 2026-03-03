"""
Risk Signals Module for Intelli-Credit.
Aggregates and monitors early warning signals from all data sources.
"""

from typing import Dict, List
from datetime import datetime


class RiskSignalAggregator:
    """Aggregates risk signals from GST analysis, research, and credit scoring."""

    SIGNAL_WEIGHTS = {
        "REVENUE_INFLATION": 15,
        "BANK_CREDIT_SHORTFALL": 10,
        "ITC_MISMATCH": 20,
        "CIRCULAR_TRADING": 25,
        "POTENTIAL_NPA": 25,
        "WILFUL_DEFAULTER": 30,
        "LOW_CIBIL": 15,
        "EXCESSIVE_CHARGES": 15,
        "YOUNG_COMPANY": 5,
        "HIGH_PROMOTER_RISK": 15,
        "HIGH_LEGAL_RISK": 15,
        "HIGH_SECTOR_RISK": 10,
        "NO_PERSONAL_GUARANTEE": 8,
    }

    def __init__(self):
        self.signals: List[Dict] = []

    def add_gst_flags(self, gst_result: Dict):
        """Add flags from GST analysis."""
        for flag in gst_result.get("risk_flags", []):
            self.signals.append({
                "source": "GST Analyzer",
                "type": flag["type"],
                "severity": flag["severity"],
                "detail": flag["explanation"],
                "timestamp": datetime.now().isoformat(),
            })

    def add_research_flags(self, research_result: Dict):
        """Add flags from research agent findings."""
        scores = research_result.get("scores", {})

        if scores.get("promoter_risk_score", 0) >= 6:
            self.signals.append({
                "source": "Research Agent",
                "type": "HIGH_PROMOTER_RISK",
                "severity": "HIGH" if scores["promoter_risk_score"] >= 8 else "MEDIUM",
                "detail": f"Promoter risk score: {scores['promoter_risk_score']}/10",
                "timestamp": datetime.now().isoformat(),
            })

        if scores.get("legal_risk_score", 0) >= 6:
            self.signals.append({
                "source": "Research Agent",
                "type": "HIGH_LEGAL_RISK",
                "severity": "HIGH" if scores["legal_risk_score"] >= 8 else "MEDIUM",
                "detail": f"Legal risk score: {scores['legal_risk_score']}/10",
                "timestamp": datetime.now().isoformat(),
            })

        if scores.get("sector_risk_score", 0) >= 7:
            self.signals.append({
                "source": "Research Agent",
                "type": "HIGH_SECTOR_RISK",
                "severity": "HIGH" if scores["sector_risk_score"] >= 9 else "MEDIUM",
                "detail": f"Sector risk score: {scores['sector_risk_score']}/10",
                "timestamp": datetime.now().isoformat(),
            })

        # eCourts signals
        ecourts = research_result.get("ecourts_data", {})
        if ecourts.get("num_cases", 0) > 3:
            self.signals.append({
                "source": "eCourts",
                "type": "EXCESSIVE_LITIGATION",
                "severity": "MEDIUM",
                "detail": f"{ecourts['num_cases']} pending cases, "
                          f"₹{ecourts.get('total_disputed_amount', 0)} Cr disputed",
                "timestamp": datetime.now().isoformat(),
            })

        # MCA signals
        mca = research_result.get("mca_data", {})
        if mca.get("wilful_defaulter", False):
            self.signals.append({
                "source": "MCA21",
                "type": "WILFUL_DEFAULTER",
                "severity": "HIGH",
                "detail": "Company/promoter is a wilful defaulter per MCA records",
                "timestamp": datetime.now().isoformat(),
            })

        if mca.get("charge_status") == "unsatisfied":
            self.signals.append({
                "source": "MCA21",
                "type": "UNSATISFIED_CHARGES",
                "severity": "MEDIUM",
                "detail": f"{mca.get('unsatisfied_charges', 0)} unsatisfied charges, "
                          f"₹{mca.get('total_charge_amount', 0)} Cr total",
                "timestamp": datetime.now().isoformat(),
            })

    def add_scoring_flags(self, scoring_result: Dict):
        """Add flags from credit scoring engine."""
        for flag in scoring_result.get("india_flags", []):
            self.signals.append({
                "source": "Credit Scoring Engine",
                "type": flag["rule"].upper().replace(" ", "_"),
                "severity": flag["severity"],
                "detail": flag["detail"],
                "timestamp": datetime.now().isoformat(),
            })

    def compute_ews_score(self) -> int:
        """
        Compute Early Warning Signal score (0-100).
        Higher = more risk.
        """
        total = 0
        for signal in self.signals:
            weight = self.SIGNAL_WEIGHTS.get(signal["type"], 5)
            if signal["severity"] == "HIGH":
                total += weight
            elif signal["severity"] == "MEDIUM":
                total += weight * 0.5
            else:
                total += weight * 0.2

        return min(100, int(total))

    def get_summary(self) -> Dict:
        """Get aggregated risk signal summary."""
        high = [s for s in self.signals if s["severity"] == "HIGH"]
        medium = [s for s in self.signals if s["severity"] == "MEDIUM"]
        low = [s for s in self.signals if s["severity"] == "LOW"]

        ews_score = self.compute_ews_score()

        if ews_score >= 60:
            overall = "HIGH"
        elif ews_score >= 30:
            overall = "MEDIUM"
        else:
            overall = "LOW"

        return {
            "total_signals": len(self.signals),
            "high_count": len(high),
            "medium_count": len(medium),
            "low_count": len(low),
            "ews_score": ews_score,
            "overall_risk": overall,
            "signals": self.signals,
            "high_signals": high,
            "medium_signals": medium,
            "low_signals": low,
        }

    def get_risk_table(self) -> List[Dict]:
        """Get signals formatted for table display."""
        return [
            {
                "Source": s["source"],
                "Type": s["type"].replace("_", " ").title(),
                "Severity": s["severity"],
                "Detail": s["detail"],
            }
            for s in sorted(
                self.signals,
                key=lambda x: {"HIGH": 0, "MEDIUM": 1, "LOW": 2}.get(x["severity"], 3),
            )
        ]
