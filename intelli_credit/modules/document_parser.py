"""
Document Parser Module for Intelli-Credit.
Handles PDF parsing (text-based and scanned) and LLM-based field extraction.
"""

import os
import json
import tempfile
from typing import Dict, List, Optional

import pandas as pd
import pdfplumber

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    import pytesseract
    from pdf2image import convert_from_path
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

try:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False


EXTRACTION_PROMPT = """You are a Chartered Accountant (CA) analyzing an Indian corporate annual report.
Extract the following fields from the text provided. Think step by step.
First identify the relevant section (e.g., Profit & Loss, Balance Sheet, Directors Report).
Then extract the values carefully.

Fields to extract:
- revenue (in INR Crores)
- ebitda (in INR Crores)
- pat (Profit After Tax in INR Crores)
- total_debt (in INR Crores)
- net_worth (in INR Crores)
- current_assets (in INR Crores)
- current_liabilities (in INR Crores)
- interest_expense (in INR Crores)
- principal_repayment (in INR Crores)
- promoter_names (list of strings)
- directors (list of strings)
- cin_number (Corporate Identity Number)
- registered_address (string)
- industry (string)
- date_of_incorporation (string)
- paid_up_capital (in INR Crores)
- promoter_contribution_pct (percentage)

Return ONLY a valid JSON object with these keys. Use null for fields you cannot find.
Do not include any markdown formatting or code blocks.

Text:
{document_text}
"""


class DocumentParser:
    """Parses PDF documents and extracts structured financial data using LLM."""

    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.llm = None
        if LLM_AVAILABLE and self.openai_api_key:
            self.llm = ChatOpenAI(
                model="gpt-4o",
                temperature=0,
                api_key=self.openai_api_key,
            )

    def _is_scanned_page(self, page_text: str, threshold: int = 100) -> bool:
        """Detect if a page is scanned (has fewer than threshold text characters)."""
        return len(page_text.strip()) < threshold

    def extract_text_pdfplumber(self, pdf_path: str) -> str:
        """Extract text from a text-based PDF using pdfplumber."""
        text_parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        return "\n\n".join(text_parts)

    def extract_text_ocr(self, pdf_path: str, dpi: int = 300) -> str:
        """Extract text from a scanned PDF using pytesseract OCR."""
        if not OCR_AVAILABLE:
            return "[OCR not available - install pytesseract and pdf2image]"
        images = convert_from_path(pdf_path, dpi=dpi)
        text_parts = []
        for img in images:
            text = pytesseract.image_to_string(img, lang="eng")
            text_parts.append(text)
        return "\n\n".join(text_parts)

    def extract_text(self, pdf_path: str) -> str:
        """
        Smart extraction: tries pdfplumber first, falls back to OCR
        if text content is insufficient.
        """
        text = self.extract_text_pdfplumber(pdf_path)

        # Check if the document appears to be scanned
        pages = text.split("\n\n")
        scanned_pages = sum(1 for p in pages if self._is_scanned_page(p))

        if scanned_pages > len(pages) * 0.5:
            # More than half pages appear scanned, use OCR
            ocr_text = self.extract_text_ocr(pdf_path)
            if len(ocr_text.strip()) > len(text.strip()):
                return ocr_text

        return text

    def extract_fields_with_llm(self, document_text: str) -> Dict:
        """Use GPT-4o to extract structured fields from document text."""
        if not self.llm:
            return self._fallback_extraction(document_text)

        prompt = ChatPromptTemplate.from_template(EXTRACTION_PROMPT)
        chain = prompt | self.llm

        # Truncate text to fit context window (keep first 12000 chars)
        truncated = document_text[:12000]

        try:
            response = chain.invoke({"document_text": truncated})
            content = response.content.strip()
            # Clean potential markdown code blocks
            if content.startswith("```"):
                content = content.split("\n", 1)[1]
                if content.endswith("```"):
                    content = content[:-3]
            return json.loads(content)
        except (json.JSONDecodeError, Exception) as e:
            print(f"LLM extraction failed: {e}")
            return self._fallback_extraction(document_text)

    def _fallback_extraction(self, text: str) -> Dict:
        """Rule-based fallback extraction when LLM is unavailable."""
        import re

        data = {
            "revenue": None,
            "ebitda": None,
            "pat": None,
            "total_debt": None,
            "net_worth": None,
            "current_assets": None,
            "current_liabilities": None,
            "interest_expense": None,
            "principal_repayment": None,
            "promoter_names": [],
            "directors": [],
            "cin_number": None,
            "registered_address": None,
            "industry": None,
            "date_of_incorporation": None,
            "paid_up_capital": None,
            "promoter_contribution_pct": None,
        }

        # Try to extract CIN
        cin_match = re.search(r"[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}", text)
        if cin_match:
            data["cin_number"] = cin_match.group()

        # Try to extract numeric values with common labels
        patterns = {
            "revenue": r"(?:revenue|turnover|total\s+income)\s*[:\s]*[₹Rs.INR\s]*([\d,]+\.?\d*)",
            "pat": r"(?:profit\s+after\s+tax|PAT|net\s+profit)\s*[:\s]*[₹Rs.INR\s]*([\d,]+\.?\d*)",
            "net_worth": r"(?:net\s+worth|shareholder.*?funds?)\s*[:\s]*[₹Rs.INR\s]*([\d,]+\.?\d*)",
            "total_debt": r"(?:total\s+(?:debt|borrowing))\s*[:\s]*[₹Rs.INR\s]*([\d,]+\.?\d*)",
        }

        for field, pattern in patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    data[field] = float(match.group(1).replace(",", ""))
                except ValueError:
                    pass

        return data

    def parse_document(self, pdf_path: str) -> Dict:
        """Full pipeline: extract text → LLM extraction → structured data."""
        text = self.extract_text(pdf_path)
        fields = self.extract_fields_with_llm(text)
        fields["_source_file"] = os.path.basename(pdf_path)
        fields["_raw_text_length"] = len(text)
        return fields

    def save_to_parquet(self, data: Dict, output_dir: str = "data/extracted") -> str:
        """Save extracted data as a parquet file."""
        os.makedirs(output_dir, exist_ok=True)
        source = data.get("_source_file", "unknown")
        filename = os.path.splitext(source)[0] + ".parquet"
        filepath = os.path.join(output_dir, filename)

        # Flatten lists for parquet storage
        flat_data = {}
        for k, v in data.items():
            if isinstance(v, list):
                flat_data[k] = json.dumps(v)
            else:
                flat_data[k] = v

        df = pd.DataFrame([flat_data])
        df.to_parquet(filepath, index=False)
        return filepath

    def parse_multiple(self, pdf_paths: List[str]) -> List[Dict]:
        """Parse multiple documents and return list of extracted data."""
        results = []
        for path in pdf_paths:
            result = self.parse_document(path)
            results.append(result)
        return results
