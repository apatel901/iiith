# Intelli-Credit | AI-Powered Corporate Credit Appraisal Engine

An end-to-end AI-powered Credit Appraisal Engine for Indian mid-sized corporate lending, built with Streamlit, XGBoost, LangChain, and SHAP.

## Features

### Pillar 1: Data Ingestor
- **PDF Parsing**: Upload annual reports, financial statements using pdfplumber (text-based) and pytesseract (scanned PDFs with OCR at 300 DPI)
- **LLM Extraction**: GPT-4o powered field extraction (Revenue, EBITDA, PAT, Debt, Net Worth, CIN, Directors, etc.)
- **GST Cross-Verification**: GSTR-3B vs bank statement analysis to detect revenue inflation, ITC fraud, and circular trading
- **Editable Data**: Manual correction of extracted values in an interactive dataframe

### Pillar 2: Research Agent
- **Web Research**: SerpAPI-powered search for fraud, litigation, NPA, and regulatory issues (with mock fallback)
- **MCA21 Lookup**: Simulated Ministry of Corporate Affairs data (charges, directors, wilful defaulter status)
- **eCourts Integration**: Simulated litigation data (case types, disputed amounts)
- **Qualitative Portal**: Factory visit observations, management interview notes, capacity utilization, collateral verification
- **Real-time Score Adjustments**: Preview how qualitative inputs affect credit scores

### Pillar 3: Credit Scoring Engine
- **15-Feature Model**: DSCR, D/E ratio, current ratio, PAT margin, revenue growth, GST/bank ratio, CIBIL score, and more
- **XGBoost Classifier**: Trained on 500 synthetic samples with SMOTE for class balance (87% accuracy)
- **Five Cs Framework**: Character (25%), Capacity (30%), Capital (20%), Collateral (15%), Conditions (10%)
- **SHAP Explainability**: Waterfall charts, feature importance plots, and auto-generated text rationale
- **India-Specific Rules**: NPA threshold (DSCR < 1.0), CIBIL < 700, ITC mismatch > 20%, wilful defaulter checks

### Pillar 4: CAM Generator
- **Professional Word Document**: 8-section Credit Appraisal Memo with tables, formatting, and risk flags
- **PDF Output**: ReportLab-generated PDF with styled tables and color-coded risk indicators
- **Audit Trail**: Lists all data sources used in the appraisal
- **Download & Email**: Direct download buttons + mock email functionality

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit (multi-page app) |
| LLM | OpenAI GPT-4o via LangChain |
| Document Parsing | pdfplumber, PyMuPDF, pytesseract |
| ML Model | XGBoost + SHAP |
| Class Imbalance | SMOTE (imbalanced-learn) |
| Visualization | Plotly |
| CAM Output | python-docx, ReportLab |
| Web Research | SerpAPI via LangChain |
| Storage | Local filesystem (parquet files) |

## Project Structure

```
intelli_credit/
├── app.py                         # Main Streamlit entry point
├── pages/
│   ├── 1_Data_Ingestor.py         # Upload & parse documents
│   ├── 2_Research_Agent.py        # Web research + qualitative inputs
│   ├── 3_Credit_Scoring.py        # Five Cs scoring + SHAP
│   └── 4_CAM_Generator.py        # Generate CAM report
├── modules/
│   ├── document_parser.py         # PDF/document parsing logic
│   ├── gst_analyzer.py            # GST vs bank statement cross-check
│   ├── research_agent.py          # LangChain web research agent
│   ├── credit_scorer.py           # XGBoost + SHAP scoring engine
│   ├── cam_generator.py           # Word/PDF CAM generation
│   └── risk_signals.py            # Early warning signal detection
├── data/
│   ├── sample_gst.csv             # Sample GSTR-3B data
│   ├── sample_bank.csv            # Sample bank statement
│   └── credit_model.pkl           # Pre-trained XGBoost model
├── templates/
│   └── cam_template.docx          # CAM Word template
├── requirements.txt
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.11+
- Tesseract OCR (for scanned PDF support): `sudo apt-get install tesseract-ocr`
- poppler-utils (for pdf2image): `sudo apt-get install poppler-utils`

### Installation

1. Clone the repository and navigate to the project:
```bash
cd intelli_credit
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables (optional — app works with mock data without these):
```bash
export OPENAI_API_KEY="your-openai-api-key"      # For GPT-4o extraction
export SERPAPI_API_KEY="your-serpapi-api-key"      # For web research
```

5. Run the application:
```bash
streamlit run app.py
```

The app will launch at `http://localhost:8501`.

## Demo Walkthrough

### Sample Company: Rajasthan Steel Pipes Ltd

The app comes pre-loaded with realistic sample data for a mid-sized steel pipe manufacturer:

| Parameter | Value |
|-----------|-------|
| Company | Rajasthan Steel Pipes Ltd |
| Revenue (FY25) | Rs. 112 Cr |
| EBITDA (FY25) | Rs. 15.2 Cr |
| Net Worth | Rs. 41 Cr |
| Loan Requested | Rs. 25 Cr (Working Capital) |
| CIBIL Score | 720 |
| Capacity Utilization | 68% |
| Pending Cases | 3 |

### Step-by-Step Demo

1. **Data Ingestor** (Page 1):
   - Click "Load Sample Data (Rajasthan Steel Pipes)" to populate financial data
   - Click "Load Sample GST Data" and "Load Sample Bank Data" in the GST & Bank Analysis tab
   - Click "Run Cross-Verification" to analyze GST vs bank statement mismatches
   - Review the circular trading risk gauge and monthly comparison charts
   - Adjust values manually in the "Manual Entry / Review" tab if needed

2. **Research Agent** (Page 2):
   - Company name and promoter names are pre-filled
   - Click "Run Research Agent" to execute web research (mock mode without API keys)
   - Review findings across Promoter Risk, Legal Risk, and Sector Risk tabs
   - View simulated MCA21 and eCourts data
   - Fill in the qualitative assessment portal with factory visit and management notes
   - Review real-time score adjustments
   - Click "Save Qualitative Data"

3. **Credit Scoring** (Page 3):
   - Click "Run Credit Scoring Engine" to train/load the XGBoost model and compute scores
   - View the Five Cs gauge dashboard (Character, Capacity, Capital, Collateral, Conditions)
   - See the decision badge (APPROVE / CONDITIONAL / REJECT)
   - Explore SHAP waterfall chart for individual explanation
   - Review feature importance and AI-generated rationale
   - Check India-specific regulatory flags

4. **CAM Generator** (Page 4):
   - Preview all 8 sections of the Credit Appraisal Memo
   - Review aggregated risk signals and EWS score
   - Click "Generate Word Document" and/or "Generate PDF Document"
   - Download the generated CAM files

## India-Specific Business Rules

| Rule | Threshold | Action |
|------|-----------|--------|
| GSTR-2A vs 3B mismatch | > 20% | HIGH risk flag (ITC fraud) |
| Bank credits shortfall | < 70% of GST turnover | MEDIUM risk flag |
| NPA threshold | DSCR < 1.0 | Flag as potential NPA (RBI 90-day rule) |
| CIBIL score | < 700 | HIGH risk on Character |
| Personal guarantee | Missing | -10 pts on Collateral |
| MCA unsatisfied charges | > loan amount | HIGH risk flag |
| Company age | < 3 years | Loan limit reduced by 30% |
| Wilful defaulter | Flagged | HIGH risk flag |

## Notes

- **Without API Keys**: The app fully functions with mock/simulated data. LLM extraction falls back to rule-based parsing, and web research uses pre-built mock results.
- **With API Keys**: Set `OPENAI_API_KEY` for GPT-4o powered extraction and risk analysis. Set `SERPAPI_API_KEY` for live web research.
- The XGBoost model is pre-trained and saved at `data/credit_model.pkl`. It auto-retrains if the file is missing.
