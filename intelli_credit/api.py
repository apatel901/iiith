"""
FastAPI Backend for IntelliCredit.
Wraps existing Python modules as REST API endpoints.
"""

import os
import sys
import json
import tempfile
import base64
from typing import Dict, List, Optional
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import io
import pandas as pd

# Add parent dir so modules can be imported
sys.path.insert(0, os.path.dirname(__file__))

from modules.document_parser import DocumentParser
from modules.gst_analyzer import GSTAnalyzer
from modules.research_agent import ResearchAgent
from modules.credit_scorer import CreditScorer
from modules.cam_generator import CAMGenerator
from modules.risk_signals import RiskSignalAggregator

app = FastAPI(title="IntelliCredit API", version="1.0.0")

# CORS for React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize modules
scorer = CreditScorer()
gst_analyzer = GSTAnalyzer()
research_agent = ResearchAgent()
cam_generator = CAMGenerator()

# ----- Pydantic Models -----

class FinancialData(BaseModel):
    revenue: float = 112
    ebitda: float = 15.2
    pat: float = 8.1
    total_debt: float = 52
    net_worth: float = 41
    current_assets: float = 60
    current_liabilities: float = 45
    interest_expense: float = 5
    principal_repayment: float = 3
    revenue_3yr_ago: float = 85
    collateral_value: float = 30
    loan_requested: float = 25
    capacity_utilization: float = 72
    cibil_score: int = 740
    company_age: int = 13
    gst_bank_ratio: float = 1.24
    iou_score: float = 17.6
    promoter_risk_score: int = 4
    legal_risk_score: int = 4
    sector_risk_score: int = 3
    mca_charge_flag: int = 1
    personal_guarantee: bool = True
    collateral_verified: bool = False
    wilful_defaulter: bool = False

class CompanyData(BaseModel):
    company_name: str = "Rajasthan Steel Pipes Ltd"
    cin: str = "U27310RJ2012PLC038945"
    date_of_incorporation: str = "2012-03-15"
    company_age: int = 13
    industry: str = "Steel Manufacturing"
    registered_address: str = "Plot No. 45, RIICO Industrial Area, Bhiwadi, Rajasthan 301019"
    promoter_names: List[str] = ["Rajesh Kumar Agarwal", "Sunita Agarwal"]
    paid_up_capital: float = 12.5
    management_cooperation: str = "Good"
    collateral_verified: bool = False
    personal_guarantee: bool = True
    wilful_defaulter: bool = False

class QualitativeData(BaseModel):
    management_cooperation: str = "Good"
    legal_cases_count: int = 3
    promoter_contribution_pct: float = 30
    collateral_verified: bool = False
    personal_guarantee: bool = True

class ResearchRequest(BaseModel):
    company_name: str = "Rajasthan Steel Pipes Ltd"
    promoter_names: List[str] = ["Rajesh Kumar Agarwal", "Sunita Agarwal"]
    industry: str = "Steel Manufacturing"

class ScoringRequest(BaseModel):
    financial_data: FinancialData = FinancialData()
    qualitative_data: QualitativeData = QualitativeData()

class CAMRequest(BaseModel):
    company_data: CompanyData = CompanyData()
    financial_data: FinancialData = FinancialData()
    qualitative_data: QualitativeData = QualitativeData()

class SimulationRequest(BaseModel):
    financial_data: FinancialData = FinancialData()
    qualitative_data: QualitativeData = QualitativeData()
    ebitda_change_pct: float = 0
    debt_equity_override: Optional[float] = None
    litigation_count: int = 3
    macro_stress: bool = False

class FullPipelineRequest(BaseModel):
    company_data: CompanyData = CompanyData()
    financial_data: FinancialData = FinancialData()
    qualitative_data: QualitativeData = QualitativeData()


# ----- API Endpoints -----

@app.get("/api/health")
def health_check():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.get("/api/sample-data")
def get_sample_data():
    """Return sample company data for demo."""
    company = CompanyData()
    financial = FinancialData()
    return {
        "company": company.model_dump(),
        "financial": financial.model_dump(),
        "financial_history": {
            "years": ["FY 2022-23", "FY 2023-24", "FY 2024-25"],
            "revenue_history": [85, 98, 112],
            "ebitda_history": [10.5, 12.8, 15.2],
            "pat_history": [5.2, 6.5, 8.1],
            "debt_history": [42, 48, 52],
            "networth_history": [32, 36, 41],
            "dscr_history": [1.6, 1.75, 1.9],
            "de_history": [1.31, 1.33, 1.27],
            "cr_history": [1.25, 1.32, 1.38],
        },
    }


@app.post("/api/upload-document")
async def upload_document(file: UploadFile = File(...)):
    """Upload and parse a PDF document."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")

    parser = DocumentParser()

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = parser.parse_document(tmp_path)
        return {
            "status": "success",
            "filename": file.filename,
            "extracted_data": result,
        }
    except Exception as e:
        raise HTTPException(500, f"Parsing failed: {str(e)}")
    finally:
        os.unlink(tmp_path)


@app.post("/api/analyze-gst")
def analyze_gst():
    """Run GST vs bank statement analysis using sample data."""
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    gst_path = os.path.join(data_dir, "sample_gst.csv")
    bank_path = os.path.join(data_dir, "sample_bank.csv")

    if not os.path.exists(gst_path) or not os.path.exists(bank_path):
        raise HTTPException(404, "Sample GST/Bank data not found")

    result = gst_analyzer.analyze(gst_path, bank_path)
    # Convert datetime objects in monthly_comparison
    for item in result.get("monthly_comparison", []):
        if "month" in item and hasattr(item["month"], "isoformat"):
            item["month"] = item["month"].isoformat()

    return result


@app.post("/api/analyze-gst-upload")
async def analyze_gst_upload(
    gst_file: UploadFile = File(...),
    bank_file: UploadFile = File(...),
):
    """Run GST analysis with uploaded files."""
    gst_df = pd.read_csv(io.BytesIO(await gst_file.read()))
    bank_df = pd.read_csv(io.BytesIO(await bank_file.read()))

    result = gst_analyzer.analyze(gst_df, bank_df)
    for item in result.get("monthly_comparison", []):
        if "month" in item and hasattr(item["month"], "isoformat"):
            item["month"] = item["month"].isoformat()

    return result


@app.post("/api/research")
def run_research(req: ResearchRequest):
    """Run AI research agent."""
    result = research_agent.run_full_research(
        company_name=req.company_name,
        promoter_names=req.promoter_names,
        industry=req.industry,
    )
    return result


@app.post("/api/score")
def run_scoring(req: ScoringRequest):
    """Run credit scoring engine."""
    fin_dict = req.financial_data.model_dump()
    qual_dict = req.qualitative_data.model_dump()

    result = scorer.score_application(fin_dict, qual_dict)

    # Generate SHAP plot paths
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    features_df = scorer.compute_features(fin_dict)
    shap_paths = scorer.generate_shap_plots(features_df, data_dir)

    # Convert SHAP plots to base64
    shap_images = {}
    for key, path in shap_paths.items():
        if os.path.exists(path):
            with open(path, "rb") as f:
                shap_images[key] = base64.b64encode(f.read()).decode()

    result["shap_images"] = shap_images

    return result


@app.post("/api/simulate")
def run_simulation(req: SimulationRequest):
    """Run what-if simulation with adjusted parameters."""
    fin_dict = req.financial_data.model_dump()
    qual_dict = req.qualitative_data.model_dump()

    # Apply simulation adjustments
    if req.ebitda_change_pct != 0:
        fin_dict["ebitda"] *= (1 + req.ebitda_change_pct / 100)

    if req.debt_equity_override is not None:
        fin_dict["total_debt"] = req.debt_equity_override * fin_dict["net_worth"]

    qual_dict["legal_cases_count"] = req.litigation_count

    if req.macro_stress:
        fin_dict["revenue"] *= 0.85
        fin_dict["ebitda"] *= 0.75
        fin_dict["capacity_utilization"] = max(30, fin_dict["capacity_utilization"] - 20)
        fin_dict["sector_risk_score"] = min(10, fin_dict["sector_risk_score"] + 3)

    result = scorer.score_application(fin_dict, qual_dict)
    return result


@app.post("/api/cam/generate")
def generate_cam(req: CAMRequest):
    """Generate CAM and return preview sections."""
    fin_dict = req.financial_data.model_dump()
    qual_dict = req.qualitative_data.model_dump()
    company_dict = req.company_data.model_dump()

    # Score the application
    scoring_result = scorer.score_application(fin_dict, qual_dict)

    # Run research
    research_result = research_agent.run_full_research(
        company_name=company_dict["company_name"],
        promoter_names=company_dict["promoter_names"],
        industry=company_dict["industry"],
    )

    # Aggregate risk signals
    risk_agg = RiskSignalAggregator()

    gst_result = None
    try:
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        gst_path = os.path.join(data_dir, "sample_gst.csv")
        bank_path = os.path.join(data_dir, "sample_bank.csv")
        if os.path.exists(gst_path) and os.path.exists(bank_path):
            gst_result = gst_analyzer.analyze(gst_path, bank_path)
            risk_agg.add_gst_flags(gst_result)
    except Exception:
        pass

    risk_agg.add_research_flags(research_result)
    risk_agg.add_scoring_flags(scoring_result)
    risk_summary = risk_agg.get_summary()

    # Set CAM data
    all_flags = risk_agg.get_risk_table()
    cam_generator.set_data(
        company_data={**company_dict, **research_result.get("mca_data", {})},
        financial_data={
            **fin_dict,
            "years": ["FY 2022-23", "FY 2023-24", "FY 2024-25"],
            "revenue_history": [85, 98, 112],
            "ebitda_history": [10.5, 12.8, 15.2],
            "pat_history": [5.2, 6.5, 8.1],
            "debt_history": [42, 48, 52],
            "networth_history": [32, 36, 41],
        },
        five_cs=scoring_result["five_cs"],
        risk_flags=all_flags,
        scoring_result=scoring_result,
        research_result=research_result,
    )

    preview = cam_generator.get_preview_sections()

    return {
        "preview": preview,
        "scoring_result": scoring_result,
        "risk_summary": risk_summary,
        "research_summary": {
            "scores": research_result.get("scores", {}),
            "mca_data": research_result.get("mca_data", {}),
            "ecourts_data": research_result.get("ecourts_data", {}),
        },
    }


@app.get("/api/cam/download/{fmt}")
def download_cam(fmt: str):
    """Download CAM as DOCX or PDF."""
    if fmt not in ("docx", "pdf"):
        raise HTTPException(400, "Format must be 'docx' or 'pdf'")

    try:
        if fmt == "docx":
            data = cam_generator.generate_docx_bytes()
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            filename = "IntelliCredit_CAM.docx"
        else:
            data = cam_generator.generate_pdf_bytes()
            media_type = "application/pdf"
            filename = "IntelliCredit_CAM.pdf"

        return StreamingResponse(
            io.BytesIO(data),
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        raise HTTPException(500, f"CAM generation failed: {str(e)}")


@app.post("/api/risk-signals")
def get_risk_signals(req: FullPipelineRequest):
    """Get aggregated risk signals."""
    fin_dict = req.financial_data.model_dump()
    qual_dict = req.qualitative_data.model_dump()
    company_dict = req.company_data.model_dump()

    scoring_result = scorer.score_application(fin_dict, qual_dict)
    research_result = research_agent.run_full_research(
        company_name=company_dict["company_name"],
        promoter_names=company_dict["promoter_names"],
        industry=company_dict["industry"],
    )

    risk_agg = RiskSignalAggregator()

    try:
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        gst_path = os.path.join(data_dir, "sample_gst.csv")
        bank_path = os.path.join(data_dir, "sample_bank.csv")
        if os.path.exists(gst_path) and os.path.exists(bank_path):
            gst_result = gst_analyzer.analyze(gst_path, bank_path)
            risk_agg.add_gst_flags(gst_result)
    except Exception:
        pass

    risk_agg.add_research_flags(research_result)
    risk_agg.add_scoring_flags(scoring_result)

    return risk_agg.get_summary()


@app.post("/api/run-pipeline")
def run_full_pipeline(req: FullPipelineRequest):
    """Run the full credit appraisal pipeline."""
    fin_dict = req.financial_data.model_dump()
    qual_dict = req.qualitative_data.model_dump()
    company_dict = req.company_data.model_dump()

    # 1. GST Analysis
    gst_result = None
    try:
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        gst_path = os.path.join(data_dir, "sample_gst.csv")
        bank_path = os.path.join(data_dir, "sample_bank.csv")
        if os.path.exists(gst_path) and os.path.exists(bank_path):
            gst_result = gst_analyzer.analyze(gst_path, bank_path)
            for item in gst_result.get("monthly_comparison", []):
                if "month" in item and hasattr(item["month"], "isoformat"):
                    item["month"] = item["month"].isoformat()
    except Exception:
        pass

    # 2. Research
    research_result = research_agent.run_full_research(
        company_name=company_dict["company_name"],
        promoter_names=company_dict["promoter_names"],
        industry=company_dict["industry"],
    )

    # Update financial data with research scores
    fin_dict["promoter_risk_score"] = research_result["scores"]["promoter_risk_score"]
    fin_dict["legal_risk_score"] = research_result["scores"]["legal_risk_score"]
    fin_dict["sector_risk_score"] = research_result["scores"]["sector_risk_score"]
    fin_dict["company_age"] = research_result["mca_data"]["company_age"]
    fin_dict["mca_charge_flag"] = 1 if research_result["mca_data"]["charge_status"] == "unsatisfied" else 0

    if gst_result:
        fin_dict["gst_bank_ratio"] = gst_result["gst_bank_ratio"]
        fin_dict["iou_score"] = gst_result["itc_mismatch_pct"]

    # 3. Credit Scoring
    scoring_result = scorer.score_application(fin_dict, qual_dict)

    # 4. SHAP
    features_df = scorer.compute_features(fin_dict)
    shap_paths = scorer.generate_shap_plots(features_df, data_dir)
    shap_images = {}
    for key, path in shap_paths.items():
        if os.path.exists(path):
            with open(path, "rb") as f:
                shap_images[key] = base64.b64encode(f.read()).decode()

    # 5. Risk Signals
    risk_agg = RiskSignalAggregator()
    if gst_result:
        risk_agg.add_gst_flags(gst_result)
    risk_agg.add_research_flags(research_result)
    risk_agg.add_scoring_flags(scoring_result)
    risk_summary = risk_agg.get_summary()

    # 6. CAM
    all_flags = risk_agg.get_risk_table()
    cam_generator.set_data(
        company_data={**company_dict, **research_result.get("mca_data", {})},
        financial_data={
            **fin_dict,
            "years": ["FY 2022-23", "FY 2023-24", "FY 2024-25"],
            "revenue_history": [85, 98, 112],
            "ebitda_history": [10.5, 12.8, 15.2],
            "pat_history": [5.2, 6.5, 8.1],
            "debt_history": [42, 48, 52],
            "networth_history": [32, 36, 41],
        },
        five_cs=scoring_result["five_cs"],
        risk_flags=all_flags,
        scoring_result=scoring_result,
        research_result=research_result,
    )
    cam_preview = cam_generator.get_preview_sections()

    return {
        "gst_analysis": gst_result,
        "research": {
            "scores": research_result.get("scores", {}),
            "mca_data": research_result.get("mca_data", {}),
            "ecourts_data": research_result.get("ecourts_data", {}),
            "promoter_risk": research_result.get("promoter_risk", {}),
            "legal_risk": research_result.get("legal_risk", {}),
            "sector_risk": research_result.get("sector_risk", {}),
        },
        "scoring": scoring_result,
        "shap_images": shap_images,
        "risk_signals": risk_summary,
        "cam_preview": cam_preview,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
