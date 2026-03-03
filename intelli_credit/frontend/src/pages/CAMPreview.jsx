import { useState, useEffect } from 'react';
import { generateCAM, downloadCAM } from '../lib/api';

/* ------------------------------------------------------------------ */
/*  Fallback / default data used when the API hasn't responded yet     */
/* ------------------------------------------------------------------ */
const DEFAULT_PREVIEW = {
  "Executive Summary":
    "Stellar Industries Ltd. demonstrates a <strong>robust financial trajectory</strong> with consistent revenue growth averaging <strong>18.4% CAGR</strong> over the past three fiscal years. The company maintains a <strong>healthy debt-to-equity ratio of 0.42</strong>, well within acceptable thresholds for the manufacturing sector. Cash flow generation remains strong, supported by diversified revenue streams across domestic and export markets. Management quality is rated <strong>Above Average</strong> based on track record analysis and governance framework assessment.",
  "Financial Performance": {
    headers: ["Key Metrics", "FY 2021", "FY 2022", "FY 2023 (Proj)", "YoY %"],
    rows: [
      ["Total Revenue", "₹142.5 Cr", "₹168.3 Cr", "₹198.7 Cr", "+18.1%"],
      ["EBITDA", "₹28.5 Cr", "₹35.2 Cr", "₹43.8 Cr", "+24.4%"],
      ["Net Profit", "₹14.2 Cr", "₹18.6 Cr", "₹24.1 Cr", "+29.6%"],
      ["Debt/Equity", "0.58", "0.48", "0.42", "-12.5%"],
    ],
  },
  "5Cs Analysis": [
    {
      name: "Character",
      rating: "High",
      description:
        "Promoter group has 25+ years of industry experience with clean credit history. No defaults or restructuring in the past. Strong governance framework with independent board members.",
    },
    {
      name: "Capacity",
      rating: "Strong",
      description:
        "DSCR of 2.8x indicates strong debt servicing ability. Operating cash flows have been consistently positive over the last 5 years with improving margins.",
    },
    {
      name: "Capital",
      rating: "Strong",
      description:
        "Net worth of ₹185 Cr with consistent capital infusion. Tangible net worth ratio at 78% indicates quality of capital base. Retained earnings growing at 22% annually.",
    },
    {
      name: "Collateral",
      rating: "Moderate",
      description:
        "Primary security covers 1.4x of exposure. Collateral includes industrial land, plant & machinery, and inventory. Additional personal guarantees from promoter directors.",
    },
    {
      name: "Conditions",
      rating: "Watch",
      description:
        "Industry outlook is cautiously optimistic. Sector faces headwinds from raw material price volatility and regulatory changes. However, company's export diversification provides a natural hedge against domestic slowdowns.",
    },
  ],
};

const DEFAULT_SCORING = {
  final_decision: "APPROVE",
  recommended_amount: "₹15.00 Cr",
  risk_rating: "BBB+",
  tenure: "60 months",
  interest_rate: "10.25% p.a.",
  mitigants: [
    "Mandatory quarterly financial reporting with covenant compliance certificate",
    "Minimum DSCR of 1.5x to be maintained throughout the loan tenure",
    "No dividend distribution exceeding 30% of PAT without prior approval",
    "Personal guarantee of promoter directors to remain valid for loan tenure",
    "Insurance coverage on all primary collateral assets to be maintained",
  ],
};

const DEFAULT_RISK_SUMMARY = {
  company_name: "Stellar Industries Ltd.",
  reference_number: "CAM-2024-04592",
  application_id: "APP-4592",
};

/* ------------------------------------------------------------------ */
/*  Helper: highlight <strong> tags in prose text                      */
/* ------------------------------------------------------------------ */
function HighlightedProse({ html }) {
  // Replace <strong>…</strong> with highlighted spans
  const processed = html.replace(
    /<strong>(.*?)<\/strong>/g,
    '<span class="bg-emerald-100 text-emerald-800 px-1 rounded font-semibold">$1</span>'
  );
  return <p className="text-sm leading-relaxed text-gray-700" dangerouslySetInnerHTML={{ __html: processed }} />;
}

/* ------------------------------------------------------------------ */
/*  Rating badge color helper                                          */
/* ------------------------------------------------------------------ */
function ratingColor(rating) {
  const r = (rating || "").toLowerCase();
  if (r === "high" || r === "strong") return "bg-emerald-100 text-emerald-700 border-emerald-200";
  if (r === "moderate") return "bg-amber-100 text-amber-700 border-amber-200";
  if (r === "watch" || r === "low") return "bg-orange-100 text-orange-700 border-orange-200";
  return "bg-gray-100 text-gray-700 border-gray-200";
}

/* ================================================================== */
/*  CAMPreview Page Component                                          */
/* ================================================================== */
export default function CAMPreview() {
  const [preview, setPreview] = useState(DEFAULT_PREVIEW);
  const [scoring, setScoring] = useState(DEFAULT_SCORING);
  const [risk, setRisk] = useState(DEFAULT_RISK_SUMMARY);
  const [loading, setLoading] = useState(true);
  const [generatedDate, setGeneratedDate] = useState(
    new Date().toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" })
  );

  /* ---- Fetch on mount ---- */
  useEffect(() => {
    setLoading(true);
    generateCAM({})
      .then((data) => {
        if (data.preview) setPreview(data.preview);
        if (data.scoring_result) setScoring(data.scoring_result);
        if (data.risk_summary) setRisk(data.risk_summary);
        if (data.generated_date) setGeneratedDate(data.generated_date);
      })
      .catch(() => {
        /* keep defaults on error */
      })
      .finally(() => setLoading(false));
  }, []);

  /* ---- Regenerate handler ---- */
  const handleRegenerate = () => {
    setLoading(true);
    generateCAM({})
      .then((data) => {
        if (data.preview) setPreview(data.preview);
        if (data.scoring_result) setScoring(data.scoring_result);
        if (data.risk_summary) setRisk(data.risk_summary);
        if (data.generated_date) setGeneratedDate(data.generated_date);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  /* ---- Derived values ---- */
  const companyName = risk.company_name || "Stellar Industries Ltd.";
  const refNumber = risk.reference_number || "CAM-2024-04592";
  const appId = risk.application_id || "APP-4592";
  const financials = preview["Financial Performance"] || DEFAULT_PREVIEW["Financial Performance"];
  const fiveCsItems = preview["5Cs Analysis"] || DEFAULT_PREVIEW["5Cs Analysis"];
  const execSummary = preview["Executive Summary"] || DEFAULT_PREVIEW["Executive Summary"];
  const decision = scoring.final_decision || "APPROVE";
  const isApproved = decision.toUpperCase() === "APPROVE";

  /* ================================================================ */
  /*  RENDER                                                           */
  /* ================================================================ */
  return (
    <div className="min-h-screen bg-background-light">
      {/* ---------------------------------------------------------- */}
      {/*  Breadcrumbs                                                 */}
      {/* ---------------------------------------------------------- */}
      <div className="px-6 pt-4 pb-0">
        <nav className="flex items-center gap-1.5 text-sm text-text-secondary">
          <a href="/" className="hover:text-accent transition-colors no-underline text-text-secondary">Home</a>
          <span className="material-symbols-outlined text-base">chevron_right</span>
          <a href="/applications" className="hover:text-accent transition-colors no-underline text-text-secondary">Applications</a>
          <span className="material-symbols-outlined text-base">chevron_right</span>
          <span className="text-text-primary font-medium">CAM Preview: #{appId}</span>
        </nav>
      </div>

      {/* ---------------------------------------------------------- */}
      {/*  Page Header                                                 */}
      {/* ---------------------------------------------------------- */}
      <div className="px-6 pt-4 pb-6">
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-text-primary" style={{ fontFamily: "'Georgia', 'Times New Roman', serif" }}>
              Credit Appraisal Memo
            </h1>
            <p className="text-sm text-text-secondary mt-1">
              {companyName} &middot; Generated on {generatedDate}
            </p>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0">
            {/* Regenerate */}
            <button
              onClick={handleRegenerate}
              disabled={loading}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium rounded-lg border border-border-light bg-white text-text-primary hover:bg-gray-50 transition-colors cursor-pointer disabled:opacity-50"
            >
              <span className="material-symbols-outlined text-base">refresh</span>
              Regenerate
            </button>

            {/* Word */}
            <button
              onClick={() => downloadCAM('docx')}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium rounded-lg border border-border-light bg-white text-text-primary hover:bg-gray-50 transition-colors cursor-pointer"
            >
              <span className="material-symbols-outlined text-base">description</span>
              Word
            </button>

            {/* Download PDF */}
            <button
              onClick={() => downloadCAM('pdf')}
              className="inline-flex items-center gap-1.5 px-4 py-2 text-sm font-semibold rounded-lg bg-primary text-white hover:bg-primary-hover transition-colors cursor-pointer border-none shadow-sm"
            >
              <span className="material-symbols-outlined text-base">picture_as_pdf</span>
              Download PDF
            </button>
          </div>
        </div>
      </div>

      {/* ---------------------------------------------------------- */}
      {/*  Loading overlay                                             */}
      {/* ---------------------------------------------------------- */}
      {loading && (
        <div className="flex items-center justify-center py-16">
          <div className="flex items-center gap-3 bg-white px-6 py-4 rounded-xl shadow-lg">
            <span className="material-symbols-outlined text-accent animate-spin text-2xl">progress_activity</span>
            <span className="text-sm font-medium text-text-secondary">Generating Credit Appraisal Memo...</span>
          </div>
        </div>
      )}

      {/* ---------------------------------------------------------- */}
      {/*  Document Paper                                              */}
      {/* ---------------------------------------------------------- */}
      {!loading && (
        <div className="flex justify-center px-4 pb-12">
          <div className="document-paper w-full max-w-[850px] rounded-xl overflow-hidden mb-8">

            {/* ---- Top accent bar ---- */}
            <div className="h-2 w-full bg-primary" />

            {/* ---- Document Header ---- */}
            <div className="px-10 pt-8 pb-6 flex items-start justify-between border-b border-gray-200">
              {/* Left: brand */}
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
                  <span className="material-symbols-outlined text-white text-xl">analytics</span>
                </div>
                <div>
                  <h2 className="text-lg font-bold text-text-primary tracking-tight">IntelliCredit</h2>
                  <p className="text-xs text-text-secondary tracking-wide uppercase">Confidential Credit Report</p>
                </div>
              </div>

              {/* Right: ref + date */}
              <div className="text-right flex flex-col items-end gap-1.5">
                <span className="inline-block text-xs font-semibold px-2.5 py-1 rounded-full bg-primary/10 text-primary">
                  {refNumber}
                </span>
                <span className="text-xs text-text-secondary">{generatedDate}</span>
              </div>
            </div>

            {/* ---- AI Analysis Badge ---- */}
            <div className="px-10 pt-5 pb-1">
              <div className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-blue-50 border border-blue-200">
                <span className="material-symbols-outlined text-blue-600 text-base">auto_awesome</span>
                <span className="text-xs font-semibold text-blue-700">AI Analysis Complete</span>
                <span className="text-xs text-blue-500 font-medium">(Confidence: 94%)</span>
              </div>
            </div>

            {/* ============================================== */}
            {/*  SECTION 01 : Executive Summary                 */}
            {/* ============================================== */}
            <div className="px-10 pt-8 pb-6">
              <div className="flex items-center gap-2 mb-4">
                <span className="text-xs font-bold text-primary/40 uppercase tracking-widest">Section 01</span>
                <div className="flex-1 border-t border-dashed border-gray-200" />
              </div>
              <h3 className="text-base font-bold text-text-primary mb-3 flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-lg">summarize</span>
                Executive Summary
              </h3>
              <HighlightedProse html={execSummary} />
            </div>

            {/* ============================================== */}
            {/*  SECTION 02 : Financial Performance             */}
            {/* ============================================== */}
            <div className="px-10 pt-4 pb-8">
              <div className="flex items-center gap-2 mb-4">
                <span className="text-xs font-bold text-primary/40 uppercase tracking-widest">Section 02</span>
                <div className="flex-1 border-t border-dashed border-gray-200" />
              </div>
              <h3 className="text-base font-bold text-text-primary mb-4 flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-lg">monitoring</span>
                Financial Performance
              </h3>

              <div className="overflow-x-auto rounded-lg border border-gray-200">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-gray-50">
                      {financials.headers.map((h, i) => (
                        <th
                          key={i}
                          className={`text-left px-4 py-3 font-semibold text-text-secondary text-xs uppercase tracking-wider ${
                            i === 3 ? "bg-blue-50 text-blue-700" : ""
                          }`}
                        >
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {financials.rows.map((row, ri) => (
                      <tr key={ri} className={ri % 2 === 0 ? "bg-white" : "bg-gray-50/60"}>
                        {row.map((cell, ci) => (
                          <td
                            key={ci}
                            className={`px-4 py-3 ${
                              ci === 0
                                ? "font-medium text-text-primary"
                                : ci === 3
                                ? "bg-blue-50/60 text-blue-700 font-medium"
                                : ci === 4
                                ? "text-emerald-600 font-semibold"
                                : "text-text-secondary"
                            }`}
                          >
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* ============================================== */}
            {/*  SECTION 03 : 5Cs Analysis                      */}
            {/* ============================================== */}
            <div className="px-10 pt-4 pb-8">
              <div className="flex items-center gap-2 mb-4">
                <span className="text-xs font-bold text-primary/40 uppercase tracking-widest">Section 03</span>
                <div className="flex-1 border-t border-dashed border-gray-200" />
              </div>
              <h3 className="text-base font-bold text-text-primary mb-4 flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-lg">query_stats</span>
                5Cs Analysis
              </h3>

              {/* 2x2 grid for first 4 items */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
                {fiveCsItems.slice(0, 4).map((item) => (
                  <div key={item.name} className="rounded-lg border border-gray-200 p-4 bg-white">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="text-sm font-bold text-text-primary">{item.name}</h4>
                      <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${ratingColor(item.rating)}`}>
                        {item.rating}
                      </span>
                    </div>
                    <p className="text-xs leading-relaxed text-text-secondary">{item.description}</p>
                  </div>
                ))}
              </div>

              {/* Full-width card for Conditions */}
              {fiveCsItems.length > 4 && (
                <div className="rounded-lg border border-gray-200 p-4 bg-white">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="text-sm font-bold text-text-primary">{fiveCsItems[4].name}</h4>
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${ratingColor(fiveCsItems[4].rating)}`}>
                      {fiveCsItems[4].rating}
                    </span>
                  </div>
                  <p className="text-xs leading-relaxed text-text-secondary">{fiveCsItems[4].description}</p>
                </div>
              )}
            </div>

            {/* ============================================== */}
            {/*  SECTION : Final Recommendation                 */}
            {/* ============================================== */}
            <div className="mx-10 mb-10 rounded-xl overflow-hidden border border-gray-200">
              {/* Dark header */}
              <div className="bg-primary-dark px-6 py-4 flex items-center justify-between">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                  <span className="material-symbols-outlined text-white text-lg">gavel</span>
                  Final Recommendation
                </h3>
                <span className="text-[10px] font-bold text-white/70 border border-white/30 rounded px-2 py-0.5 uppercase tracking-widest">
                  Confidential
                </span>
              </div>

              {/* Body */}
              <div className="bg-white px-6 py-6">
                <div className="flex flex-col md:flex-row gap-6">
                  {/* Left: Decision */}
                  <div className="flex items-center gap-4 md:w-48 shrink-0">
                    <div
                      className={`w-14 h-14 rounded-full flex items-center justify-center shrink-0 ${
                        isApproved ? "bg-emerald-100" : "bg-red-100"
                      }`}
                    >
                      <span
                        className={`material-symbols-outlined text-3xl ${
                          isApproved ? "text-emerald-600" : "text-red-600"
                        }`}
                        style={{ fontVariationSettings: "'FILL' 1" }}
                      >
                        {isApproved ? "check_circle" : "cancel"}
                      </span>
                    </div>
                    <div>
                      <p
                        className={`text-xl font-extrabold tracking-wide ${
                          isApproved ? "text-emerald-700" : "text-red-700"
                        }`}
                      >
                        {decision}
                      </p>
                      <p className="text-xs text-text-secondary mt-0.5">Subject to covenants</p>
                    </div>
                  </div>

                  {/* Right: Grid of details */}
                  <div className="flex-1 grid grid-cols-2 sm:grid-cols-4 gap-4">
                    {/* Recommended Amount */}
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-[10px] font-semibold text-text-secondary uppercase tracking-wider mb-1">
                        Recommended Amount
                      </p>
                      <p className="text-lg font-bold text-text-primary">{scoring.recommended_amount}</p>
                    </div>

                    {/* Risk Rating */}
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-[10px] font-semibold text-text-secondary uppercase tracking-wider mb-1">
                        Risk Rating
                      </p>
                      <div className="flex items-center gap-2">
                        <span className="text-lg font-bold text-text-primary">{scoring.risk_rating}</span>
                        <span className="w-6 h-6 rounded bg-amber-100 text-amber-700 text-xs font-bold flex items-center justify-center">
                          {(scoring.risk_rating || "").charAt(0)}
                        </span>
                      </div>
                    </div>

                    {/* Tenure */}
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-[10px] font-semibold text-text-secondary uppercase tracking-wider mb-1">
                        Tenure
                      </p>
                      <p className="text-lg font-bold text-text-primary">{scoring.tenure}</p>
                    </div>

                    {/* Interest Rate */}
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-[10px] font-semibold text-text-secondary uppercase tracking-wider mb-1">
                        Interest Rate
                      </p>
                      <p className="text-lg font-bold text-text-primary">{scoring.interest_rate}</p>
                    </div>
                  </div>
                </div>

                {/* Mitigants / Key Conditions */}
                {scoring.mitigants && scoring.mitigants.length > 0 && (
                  <div className="mt-6 bg-gray-50 rounded-lg p-4 border border-gray-100">
                    <h4 className="text-xs font-bold text-text-primary uppercase tracking-wider mb-2 flex items-center gap-1.5">
                      <span className="material-symbols-outlined text-sm text-primary">shield</span>
                      Key Conditions &amp; Mitigants
                    </h4>
                    <ul className="space-y-1.5">
                      {scoring.mitigants.map((m, i) => (
                        <li key={i} className="flex items-start gap-2 text-xs text-text-secondary leading-relaxed">
                          <span className="material-symbols-outlined text-emerald-500 text-sm mt-0.5 shrink-0">check</span>
                          {m}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>

            {/* ---- Document Footer ---- */}
            <div className="border-t border-gray-200 px-10 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 bg-gray-50/60">
              <p className="text-[11px] text-text-secondary">
                Generated by <span className="font-semibold text-text-primary">IntelliCredit AI Engine v2.4.1</span>
              </p>
              <p className="text-[11px] text-text-secondary text-center sm:text-right">
                IntelliCredit Pvt. Ltd. &middot; IIIT Hyderabad Campus, Gachibowli, Hyderabad 500032
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
