"""
Research Agent Module for Intelli-Credit.
Uses LangChain + SerpAPI for web research on company/promoter risk,
and simulates MCA21 + eCourts lookups.
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import random

try:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False

try:
    from langchain_community.utilities import SerpAPIWrapper
    SERP_AVAILABLE = True
except ImportError:
    SERP_AVAILABLE = False


RISK_ANALYSIS_PROMPT = """You are a credit risk analyst at an Indian bank evaluating a corporate loan application.

Analyze the following web search results about {entity_type} "{entity_name}".
Search query was: "{query}"

Search Results:
{search_results}

Based on these results, provide:
1. A risk score from 0 to 10 (0 = no risk, 10 = extremely high risk)
2. A detailed summary of findings
3. Key risk factors identified
4. Any regulatory or legal concerns

Return ONLY a valid JSON object with these keys:
- "score": integer 0-10
- "summary": string
- "risk_factors": list of strings
- "sources": list of strings (URLs or article titles if found)

Do not include any markdown formatting or code blocks.
"""


class ResearchAgent:
    """LangChain-based research agent for company and promoter risk assessment."""

    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        serpapi_key: Optional[str] = None,
    ):
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.serpapi_key = serpapi_key or os.getenv("SERPAPI_API_KEY")

        self.llm = None
        if LLM_AVAILABLE and self.openai_api_key:
            self.llm = ChatOpenAI(
                model="gpt-4o",
                temperature=0,
                api_key=self.openai_api_key,
            )

        self.search = None
        if SERP_AVAILABLE and self.serpapi_key:
            self.search = SerpAPIWrapper(serpapi_api_key=self.serpapi_key)

    def _web_search(self, query: str) -> str:
        """Execute a web search using SerpAPI or return mock results."""
        if self.search:
            try:
                return self.search.run(query)
            except Exception as e:
                return f"Search failed: {e}. Using simulated results."

        # Simulated search results for demo
        return self._mock_search_results(query)

    def _mock_search_results(self, query: str) -> str:
        """Generate realistic mock search results for demo purposes."""
        query_lower = query.lower()

        if "fraud" in query_lower or "litigation" in query_lower:
            return (
                "1. Economic Times (Jan 2025): No major fraud cases reported against the company. "
                "Minor civil disputes pending in Rajasthan High Court. "
                "2. Moneycontrol (Dec 2024): Company was mentioned in connection with delayed GST "
                "filings in Q2 2024, subsequently resolved. "
                "3. LiveLaw (Nov 2024): Three commercial disputes pending resolution, "
                "total disputed amount approximately ₹2.3 Cr."
            )
        elif "court case" in query_lower or "criminal" in query_lower:
            return (
                "1. eCourts India (2025): No criminal cases found against promoter. "
                "2. Bar and Bench (2024): Promoter appeared as respondent in a civil "
                "property dispute (routine commercial matter). "
                "3. India Kanoon: One cheque bounce case (NI Act 138) filed in 2023, "
                "matter compounded."
            )
        elif "sector" in query_lower or "headwinds" in query_lower:
            return (
                "1. Business Standard (Feb 2025): Indian steel pipe sector showing resilience "
                "with 12% growth expected in FY25-26 driven by infrastructure push. "
                "2. ICRA Report (Jan 2025): Mid-size steel manufacturers face margin pressure "
                "from rising raw material costs. EBITDA margins expected at 8-12%. "
                "3. ET InfraHack (2025): Government's Jal Jeevan Mission driving demand "
                "for steel pipes in rural water supply. Positive outlook."
            )
        else:
            return (
                "No significant adverse results found in web search. "
                "Company appears to have normal business operations."
            )

    def _analyze_with_llm(
        self, entity_name: str, entity_type: str, query: str, search_results: str
    ) -> Dict:
        """Use GPT-4o to analyze search results and generate risk score."""
        if not self.llm:
            return self._fallback_analysis(entity_type, search_results)

        prompt = ChatPromptTemplate.from_template(RISK_ANALYSIS_PROMPT)
        chain = prompt | self.llm

        try:
            response = chain.invoke({
                "entity_type": entity_type,
                "entity_name": entity_name,
                "query": query,
                "search_results": search_results,
            })
            content = response.content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1]
                if content.endswith("```"):
                    content = content[:-3]
            return json.loads(content)
        except (json.JSONDecodeError, Exception):
            return self._fallback_analysis(entity_type, search_results)

    def _fallback_analysis(self, entity_type: str, search_results: str) -> Dict:
        """Rule-based analysis when LLM is not available."""
        text = search_results.lower()

        score = 3  # Base score
        risk_factors = []

        high_risk_keywords = ["fraud", "criminal", "wilful defaulter", "npa", "ed raid", "sebi action"]
        medium_risk_keywords = ["litigation", "dispute", "delayed", "penalty", "default"]
        positive_keywords = ["no adverse", "resilience", "growth", "positive outlook"]

        for kw in high_risk_keywords:
            if kw in text:
                score += 2
                risk_factors.append(f"High-risk keyword detected: {kw}")

        for kw in medium_risk_keywords:
            if kw in text:
                score += 1
                risk_factors.append(f"Medium-risk keyword detected: {kw}")

        for kw in positive_keywords:
            if kw in text:
                score -= 1
                risk_factors.append(f"Positive signal: {kw}")

        score = max(0, min(10, score))

        return {
            "score": score,
            "summary": f"Automated analysis of {entity_type}. "
                       f"Found {len(risk_factors)} signals in search results.",
            "risk_factors": risk_factors if risk_factors else ["No significant risk factors detected"],
            "sources": ["Automated keyword analysis (LLM unavailable)"],
        }

    def research_promoter_risk(
        self, company_name: str, promoter_names: List[str]
    ) -> Dict:
        """Research promoter-specific risks."""
        all_results = []
        for name in promoter_names:
            query = f"{name} court case OR criminal OR wilful defaulter India"
            results = self._web_search(query)
            analysis = self._analyze_with_llm(name, "promoter", query, results)
            analysis["promoter_name"] = name
            analysis["raw_search_results"] = results
            all_results.append(analysis)

        # Aggregate: take maximum score across promoters
        max_score = max(r["score"] for r in all_results) if all_results else 3
        all_factors = []
        for r in all_results:
            all_factors.extend(r.get("risk_factors", []))

        return {
            "score": max_score,
            "individual_results": all_results,
            "combined_risk_factors": all_factors,
            "summary": f"Promoter risk assessment across {len(promoter_names)} promoter(s). "
                       f"Highest individual score: {max_score}/10.",
        }

    def research_legal_risk(self, company_name: str) -> Dict:
        """Research legal and regulatory risks."""
        query = f"{company_name} fraud OR litigation OR NPA OR RBI OR SEBI OR ED 2024 2025"
        results = self._web_search(query)
        analysis = self._analyze_with_llm(company_name, "company", query, results)
        analysis["raw_search_results"] = results
        return analysis

    def research_sector_risk(self, company_name: str, industry: str) -> Dict:
        """Research sector/industry-level risks."""
        query = f"{company_name} sector {industry} headwinds India 2025"
        results = self._web_search(query)
        analysis = self._analyze_with_llm(
            company_name, f"company in {industry} sector", query, results
        )
        analysis["raw_search_results"] = results
        return analysis

    @staticmethod
    def mock_mca21_lookup(company_name: str) -> Dict:
        """
        Simulate MCA21 (Ministry of Corporate Affairs) lookup.
        Returns company registry information.
        """
        return {
            "company_name": company_name,
            "cin": "U27310RJ2012PLC038945",
            "date_of_incorporation": "2012-03-15",
            "company_age": 13,
            "paid_up_capital": 12.5,  # In Crores
            "authorized_capital": 25.0,
            "company_status": "Active",
            "company_class": "Private",
            "category": "Company limited by Shares",
            "registered_address": "Plot No. 45, RIICO Industrial Area, Bhiwadi, Rajasthan 301019",
            "charge_status": "unsatisfied",
            "num_charges": 4,
            "satisfied_charges": 2,
            "unsatisfied_charges": 2,
            "total_charge_amount": 18.5,  # In Crores
            "director_din_list": [
                {"din": "07234561", "name": "Rajesh Kumar Agarwal", "designation": "Managing Director"},
                {"din": "07234562", "name": "Sunita Agarwal", "designation": "Whole-time Director"},
                {"din": "08345672", "name": "Amit Sharma", "designation": "Independent Director"},
            ],
            "wilful_defaulter": False,
            "annual_filing_status": "Up to date",
            "last_agm_date": "2024-09-30",
        }

    @staticmethod
    def mock_ecourts_lookup(company_name: str, promoter_names: List[str]) -> Dict:
        """
        Simulate eCourts lookup for pending litigation.
        """
        return {
            "company_name": company_name,
            "num_cases": 3,
            "case_types": [
                "Civil Suit - Recovery of Money",
                "Arbitration - Commercial Dispute",
                "NI Act Section 138 - Cheque Bounce",
            ],
            "case_details": [
                {
                    "case_number": "CS/234/2023",
                    "court": "Rajasthan High Court",
                    "type": "Civil Suit - Recovery of Money",
                    "status": "Pending",
                    "filing_date": "2023-05-12",
                    "amount_disputed": 1.2,  # Crores
                    "party_role": "Defendant",
                },
                {
                    "case_number": "ARB/89/2024",
                    "court": "NCLT Jaipur Bench",
                    "type": "Arbitration - Commercial Dispute",
                    "status": "Pending",
                    "filing_date": "2024-01-20",
                    "amount_disputed": 0.8,
                    "party_role": "Respondent",
                },
                {
                    "case_number": "CC/567/2023",
                    "court": "Bhiwadi District Court",
                    "type": "NI Act Section 138",
                    "status": "Compounded",
                    "filing_date": "2023-08-15",
                    "amount_disputed": 0.15,
                    "party_role": "Accused",
                },
            ],
            "promoter_cases": [],
            "latest_date": "2024-01-20",
            "total_disputed_amount": 2.15,
        }

    def run_full_research(
        self,
        company_name: str,
        promoter_names: List[str],
        industry: str = "Steel Manufacturing",
    ) -> Dict:
        """Run complete research pipeline and return all findings."""
        promoter_risk = self.research_promoter_risk(company_name, promoter_names)
        legal_risk = self.research_legal_risk(company_name)
        sector_risk = self.research_sector_risk(company_name, industry)
        mca_data = self.mock_mca21_lookup(company_name)
        ecourts_data = self.mock_ecourts_lookup(company_name, promoter_names)

        return {
            "promoter_risk": promoter_risk,
            "legal_risk": legal_risk,
            "sector_risk": sector_risk,
            "mca_data": mca_data,
            "ecourts_data": ecourts_data,
            "scores": {
                "promoter_risk_score": promoter_risk["score"],
                "legal_risk_score": legal_risk["score"],
                "sector_risk_score": sector_risk["score"],
            },
        }
