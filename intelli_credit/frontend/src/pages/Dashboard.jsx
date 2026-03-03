import { useState, useEffect } from 'react';
import { runFullPipeline, fetchSampleData } from '../lib/api';

/* ------------------------------------------------------------------ */
/*  Helper: colour logic for 5Cs score badges & status pills          */
/* ------------------------------------------------------------------ */
const scoreColor = (s) => {
  if (s >= 80) return { bg: 'bg-emerald-100', text: 'text-emerald-700', ring: 'ring-emerald-300', label: 'Excellent' };
  if (s >= 65) return { bg: 'bg-lime-100', text: 'text-lime-700', ring: 'ring-lime-300', label: 'Good' };
  if (s >= 50) return { bg: 'bg-amber-100', text: 'text-amber-700', ring: 'ring-amber-300', label: 'Moderate' };
  return { bg: 'bg-red-100', text: 'text-red-700', ring: 'ring-red-300', label: 'Weak' };
};

const riskCategoryFromScore = (score) => {
  if (score >= 80) return { label: 'Low', color: 'text-emerald-600', bg: 'bg-emerald-500' };
  if (score >= 65) return { label: 'Moderate-Low', color: 'text-lime-600', bg: 'bg-lime-500' };
  if (score >= 50) return { label: 'Moderate', color: 'text-amber-600', bg: 'bg-amber-500' };
  return { label: 'High', color: 'text-red-600', bg: 'bg-red-500' };
};

const decisionStyle = (d) => {
  const v = (d || '').toUpperCase();
  if (v.includes('APPROVE') && !v.includes('CONDITIONAL'))
    return { color: 'text-emerald-600', dot: 'bg-emerald-500', bg: 'bg-emerald-50' };
  if (v.includes('CONDITIONAL'))
    return { color: 'text-amber-600', dot: 'bg-amber-500', bg: 'bg-amber-50' };
  return { color: 'text-red-600', dot: 'bg-red-500', bg: 'bg-red-50' };
};

/* ------------------------------------------------------------------ */
/*  5Cs metadata (icons, subtitles, weights, key-indicator labels)    */
/* ------------------------------------------------------------------ */
const fiveCsMeta = {
  character: {
    icon: 'psychology',
    iconBg: 'bg-blue-100 text-blue-600',
    subtitle: 'Integrity & Credit History',
    weight: '25%',
    indicators: ['Credit History', 'Repayment', 'Compliance'],
  },
  capacity: {
    icon: 'trending_up',
    iconBg: 'bg-indigo-100 text-indigo-600',
    subtitle: 'Ability to Repay',
    weight: '30%',
    indicators: ['Revenue Trend', 'DSCR', 'Cash Flow'],
  },
  capital: {
    icon: 'account_balance',
    iconBg: 'bg-amber-100 text-amber-600',
    subtitle: 'Financial Strength',
    weight: '20%',
    indicators: ['Net Worth', 'Leverage', 'Reserves'],
  },
  collateral: {
    icon: 'real_estate_agent',
    iconBg: 'bg-teal-100 text-teal-600',
    subtitle: 'Security & Assets',
    weight: '15%',
    indicators: ['Asset Cover', 'Valuation', 'Lien Status'],
  },
  conditions: {
    icon: 'public',
    iconBg: 'bg-red-100 text-red-600',
    subtitle: 'Market & Environment',
    weight: '10%',
    indicators: ['Sector Outlook', 'Regulation', 'Macro Risk'],
  },
};

/* ------------------------------------------------------------------ */
/*  Circular progress ring (SVG)                                      */
/* ------------------------------------------------------------------ */
function ScoreRing({ score, size = 120, stroke = 10 }) {
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const pct = Math.min(Math.max(score, 0), 100);
  const offset = circ - (pct / 100) * circ;

  let ringColor = '#10B981';
  if (score < 50) ringColor = '#EF4444';
  else if (score < 65) ringColor = '#F59E0B';
  else if (score < 80) ringColor = '#84CC16';

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      <circle cx={size / 2} cy={size / 2} r={radius} fill="none"
        stroke="#E2E8F0" strokeWidth={stroke} />
      <circle cx={size / 2} cy={size / 2} r={radius} fill="none"
        stroke={ringColor} strokeWidth={stroke}
        strokeDasharray={circ} strokeDashoffset={offset}
        strokeLinecap="round"
        className="transition-all duration-1000 ease-out" />
    </svg>
  );
}

/* ------------------------------------------------------------------ */
/*  Sector gauge (small circular)                                     */
/* ------------------------------------------------------------------ */
function SectorGauge({ value = 62, size = 80, stroke = 8 }) {
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const offset = circ - (value / 100) * circ;

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      <circle cx={size / 2} cy={size / 2} r={radius} fill="none"
        stroke="#E2E8F0" strokeWidth={stroke} />
      <circle cx={size / 2} cy={size / 2} r={radius} fill="none"
        stroke="#F59E0B" strokeWidth={stroke}
        strokeDasharray={circ} strokeDashoffset={offset}
        strokeLinecap="round" />
    </svg>
  );
}

/* ================================================================== */
/*  MAIN COMPONENT                                                    */
/* ================================================================== */
export default function Dashboard() {
  const [loading, setLoading] = useState(true);
  const [company, setCompany] = useState(null);
  const [pipeline, setPipeline] = useState(null);
  const [error, setError] = useState(null);

  /* ---- fetch on mount ---- */
  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        setLoading(true);
        const sampleData = await fetchSampleData();
        if (cancelled) return;
        setCompany(sampleData);

        const results = await runFullPipeline(sampleData);
        if (cancelled) return;
        setPipeline(results);
      } catch (err) {
        if (!cancelled) setError(err.message || 'Failed to load data');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => { cancelled = true; };
  }, []);

  /* ---- refresh handler ---- */
  const handleRefresh = async () => {
    try {
      setLoading(true);
      const sampleData = await fetchSampleData();
      setCompany(sampleData);
      const results = await runFullPipeline(sampleData);
      setPipeline(results);
    } catch (err) {
      setError(err.message || 'Refresh failed');
    } finally {
      setLoading(false);
    }
  };

  /* ================================================================ */
  /*  LOADING STATE                                                   */
  /* ================================================================ */
  if (loading) {
    return (
      <div className="min-h-screen bg-background-light flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-accent border-t-transparent" />
          <p className="text-text-secondary font-medium text-sm">Analyzing credit data&hellip;</p>
        </div>
      </div>
    );
  }

  /* ================================================================ */
  /*  ERROR STATE                                                     */
  /* ================================================================ */
  if (error) {
    return (
      <div className="min-h-screen bg-background-light flex items-center justify-center">
        <div className="bg-card-white border border-red-200 rounded-xl shadow-card p-8 max-w-md text-center space-y-3">
          <span className="material-symbols-outlined text-red-500 text-4xl">error</span>
          <p className="text-primary font-semibold">Something went wrong</p>
          <p className="text-text-secondary text-sm">{error}</p>
          <button onClick={handleRefresh}
            className="mt-2 px-4 py-2 bg-accent text-white rounded-lg text-sm font-medium hover:bg-accent/90 transition">
            Retry
          </button>
        </div>
      </div>
    );
  }

  /* ================================================================ */
  /*  EXTRACT DATA                                                    */
  /* ================================================================ */
  const scoring    = pipeline?.scoring  || {};
  const gst        = pipeline?.gst_analysis || {};
  const research   = pipeline?.research || {};
  const fiveCs     = scoring.five_cs    || {};
  const finalScore = scoring.final_score ?? 72;
  const decision   = scoring.decision   ?? 'CONDITIONAL';
  const pd         = scoring.probability_of_default ?? 3.2;
  const sectorAvg  = scoring.sector_avg_pd ?? 4.1;

  const companyName = company?.company_name || 'Rajasthan Steel Pipes Ltd';
  const companyId   = company?.company_id   || 'RSPL-2024-001';
  const industry    = company?.industry     || 'Steel Manufacturing';

  const ebitdaHistory = company?.ebitda_history || [420, 485, 530, 510, 575];
  const ebitdaYears   = company?.ebitda_years  || ['FY20', 'FY21', 'FY22', 'FY23', 'FY24'];

  const gstQuarters = gst?.quarterly_comparison || [
    { quarter: 'Q1 FY24', bank: 84, gst: 78, variance: 7.1 },
    { quarter: 'Q2 FY24', bank: 91, gst: 88, variance: 3.3 },
    { quarter: 'Q3 FY24', bank: 79, gst: 82, variance: -3.7 },
    { quarter: 'Q4 FY24', bank: 95, gst: 91, variance: 4.2 },
  ];

  const litigationCases = research?.litigation_cases ?? 3;
  const litigationRisk  = research?.litigation_risk  ?? 35;
  const sectorRiskScore = research?.sector_risk_score ?? 62;
  const sectorLabel     = research?.sector_label || industry;

  const riskCat = riskCategoryFromScore(finalScore);
  const ds      = decisionStyle(decision);

  /* latest ebitda YoY change */
  const ebitdaLatest = ebitdaHistory[ebitdaHistory.length - 1] || 0;
  const ebitdaPrev   = ebitdaHistory[ebitdaHistory.length - 2] || 1;
  const ebitdaChange = (((ebitdaLatest - ebitdaPrev) / ebitdaPrev) * 100).toFixed(1);
  const ebitdaMax    = Math.max(...ebitdaHistory, 1);

  /* ================================================================ */
  /*  5Cs table rows                                                  */
  /* ================================================================ */
  const fiveCsRows = ['character', 'capacity', 'capital', 'collateral', 'conditions'].map((key) => {
    const meta  = fiveCsMeta[key];
    const raw   = fiveCs[key];
    const score = typeof raw === 'object' ? (raw.score ?? 0) : (raw ?? 0);
    const sc    = scoreColor(score);
    return { key, meta, score, sc };
  });

  /* ================================================================ */
  /*  RENDER                                                          */
  /* ================================================================ */
  return (
    <div className="min-h-screen bg-background-light pb-12">
      {/* ============================================================ */}
      {/*  TOP HEADER                                                  */}
      {/* ============================================================ */}
      <header className="bg-card-white border-b border-border-light shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          {/* left */}
          <div className="flex items-center gap-4">
            <div className="h-12 w-12 rounded-xl bg-primary flex items-center justify-center">
              <span className="material-symbols-outlined text-white text-xl">analytics</span>
            </div>
            <div>
              <div className="flex items-center gap-3">
                <h1 className="text-xl font-bold text-primary">{companyName}</h1>
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-accent/10 text-accent">
                  {companyId}
                </span>
              </div>
              <p className="text-text-secondary text-sm mt-0.5 flex items-center gap-1.5">
                <span className="material-symbols-outlined text-base">factory</span>
                {industry}
              </p>
            </div>
          </div>

          {/* right */}
          <div className="flex items-center gap-3">
            <button className="inline-flex items-center gap-2 px-4 py-2 border border-border-light rounded-lg text-sm font-medium text-primary hover:bg-gray-50 transition">
              <span className="material-symbols-outlined text-base">download</span>
              Export Report
            </button>
            <button onClick={handleRefresh}
              className="inline-flex items-center gap-2 px-4 py-2 bg-primary text-white rounded-lg text-sm font-medium hover:bg-primary-hover transition">
              <span className="material-symbols-outlined text-base">refresh</span>
              Refresh Analysis
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 mt-6 space-y-6">
        {/* ============================================================ */}
        {/*  KPI CARD ROW                                                */}
        {/* ============================================================ */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {/* -- Credit Risk Score -- */}
          <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex flex-col items-center">
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-3">Credit Risk Score</p>
            <div className="relative">
              <ScoreRing score={finalScore} size={120} stroke={10} />
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-3xl font-extrabold text-primary">{finalScore}</span>
                <span className="text-[10px] text-text-secondary font-medium">/100</span>
              </div>
            </div>
            <span className={`mt-3 text-sm font-semibold ${riskCat.color}`}>{riskCat.label} Risk</span>
            <span className="text-xs text-text-secondary mt-1 flex items-center gap-1">
              <span className="material-symbols-outlined text-emerald-500 text-sm">trending_up</span>
              +2.4 from last quarter
            </span>
          </div>

          {/* -- Risk Category -- */}
          <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex flex-col">
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-3">Risk Category</p>
            <p className={`text-2xl font-bold ${riskCat.color}`}>{riskCat.label}</p>
            <p className="text-text-secondary text-xs mt-1">Stability outlook: Stable</p>
            <div className="mt-auto pt-4">
              <div className="flex items-center justify-between text-[10px] text-text-secondary mb-1">
                <span>High</span><span>Low</span>
              </div>
              <div className="h-2 rounded-full bg-gray-100 overflow-hidden">
                <div className={`h-full rounded-full ${riskCat.bg} transition-all duration-700`}
                  style={{ width: `${finalScore}%` }} />
              </div>
            </div>
          </div>

          {/* -- Decision Status -- */}
          <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex flex-col">
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-3">Decision Status</p>
            <div className="flex items-center gap-2">
              <span className={`h-3 w-3 rounded-full ${ds.dot}`}
                style={{ animation: 'pulse-dot 2s ease-in-out infinite' }} />
              <span className={`text-2xl font-bold ${ds.color}`}>{decision}</span>
            </div>
            <p className="text-text-secondary text-xs mt-2">Awaiting CRO Approval</p>
            <div className={`mt-auto pt-4 rounded-lg px-3 py-2 ${ds.bg} text-xs ${ds.color} font-medium flex items-center gap-1.5`}>
              <span className="material-symbols-outlined text-sm">info</span>
              Subject to conditions review
            </div>
          </div>

          {/* -- Probability of Default (1Y) -- */}
          <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex flex-col">
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-3">Prob. of Default (1Y)</p>
            <p className="text-3xl font-extrabold text-primary">{pd}%</p>
            <div className="flex items-center gap-2 mt-2">
              <span className="text-xs text-text-secondary">Sector Avg:</span>
              <span className="text-xs font-semibold text-amber-600">{sectorAvg}%</span>
            </div>
            <div className="mt-auto pt-4 flex items-center gap-1.5 text-xs text-emerald-600 font-medium">
              <span className="material-symbols-outlined text-sm">check_circle</span>
              Below sector average
            </div>
          </div>
        </section>

        {/* ============================================================ */}
        {/*  FINANCIAL & OPERATIONAL INSIGHTS                           */}
        {/* ============================================================ */}
        <section>
          <h2 className="text-lg font-bold text-primary mb-4">Financial &amp; Operational Insights</h2>
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

            {/* -- EBITDA Trend (5Y) -- */}
            <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <p className="text-sm font-semibold text-primary">EBITDA Trend (5Y)</p>
                  <p className="text-xs text-text-secondary">In Crores</p>
                </div>
                <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold ${
                  Number(ebitdaChange) >= 0 ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
                }`}>
                  <span className="material-symbols-outlined text-sm">
                    {Number(ebitdaChange) >= 0 ? 'trending_up' : 'trending_down'}
                  </span>
                  {ebitdaChange}% YoY
                </span>
              </div>
              {/* bar chart */}
              <div className="flex items-end gap-3 h-36">
                {ebitdaHistory.map((val, i) => (
                  <div key={i} className="flex-1 flex flex-col items-center gap-1">
                    <span className="text-[10px] font-semibold text-primary">{val}</span>
                    <div className="w-full rounded-t-md bg-accent/80 transition-all duration-700"
                      style={{ height: `${(val / ebitdaMax) * 100}%` }} />
                    <span className="text-[10px] text-text-secondary">{ebitdaYears[i] || `Y${i + 1}`}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* -- GST vs Bank Credits -- */}
            <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5">
              <p className="text-sm font-semibold text-primary mb-1">GST vs Bank Credits</p>
              <p className="text-xs text-text-secondary mb-4">Quarterly variance analysis</p>
              <div className="space-y-3">
                {gstQuarters.map((q, i) => {
                  const maxVal = Math.max(q.bank, q.gst, 1);
                  return (
                    <div key={i}>
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs font-medium text-primary">{q.quarter}</span>
                        <span className={`text-[10px] font-semibold ${q.variance >= 0 ? 'text-emerald-600' : 'text-red-500'}`}>
                          {q.variance >= 0 ? '+' : ''}{q.variance}%
                        </span>
                      </div>
                      <div className="flex gap-1 h-4">
                        <div className="rounded-sm bg-accent transition-all duration-500"
                          style={{ width: `${(q.bank / maxVal) * 50}%` }} />
                        <div className="rounded-sm bg-amber-400 transition-all duration-500"
                          style={{ width: `${(q.gst / maxVal) * 50}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
              {/* legend */}
              <div className="flex items-center gap-4 mt-4 text-[10px] text-text-secondary">
                <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-sm bg-accent inline-block" /> Bank Credits</span>
                <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-sm bg-amber-400 inline-block" /> GST Returns</span>
              </div>
            </div>

            {/* -- Stacked: Litigation Risk + Sector Risk -- */}
            <div className="flex flex-col gap-5">
              {/* Litigation Risk */}
              <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex-1">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-semibold text-primary">Litigation Risk</p>
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold bg-amber-100 text-amber-700">
                    {litigationCases} active cases
                  </span>
                </div>
                <div className="h-2.5 rounded-full overflow-hidden"
                  style={{ background: 'linear-gradient(90deg, #10B981 0%, #F59E0B 50%, #EF4444 100%)' }}>
                  <div className="h-full bg-transparent relative">
                    <div className="absolute top-1/2 -translate-y-1/2 h-4 w-1 rounded bg-white shadow"
                      style={{ left: `${litigationRisk}%` }} />
                  </div>
                </div>
                <div className="flex justify-between text-[10px] text-text-secondary mt-1">
                  <span>Low</span><span>High</span>
                </div>
              </div>

              {/* Sector Risk */}
              <div className="bg-card-white border border-border-light rounded-2xl shadow-card p-5 flex-1 flex flex-col items-center">
                <p className="text-sm font-semibold text-primary mb-2 self-start">Sector Risk</p>
                <div className="relative">
                  <SectorGauge value={sectorRiskScore} size={80} stroke={8} />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-lg font-bold text-primary">{sectorRiskScore}</span>
                  </div>
                </div>
                <span className="text-xs text-text-secondary mt-2">{sectorLabel}</span>
              </div>
            </div>
          </div>
        </section>

        {/* ============================================================ */}
        {/*  5Cs RISK BREAKDOWN TABLE                                    */}
        {/* ============================================================ */}
        <section>
          <h2 className="text-lg font-bold text-primary mb-4">5Cs Risk Breakdown</h2>
          <div className="bg-card-white border border-border-light rounded-2xl shadow-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="border-b border-border-light bg-gray-50/60">
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary">Category</th>
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary">Key Indicators</th>
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary text-center">Weight</th>
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary text-center">Score /100</th>
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary text-center">Status</th>
                    <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wider text-text-secondary text-center">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {fiveCsRows.map(({ key, meta, score, sc }, idx) => (
                    <tr key={key}
                      className={`border-b border-border-light last:border-0 hover:bg-gray-50/40 transition ${idx % 2 === 0 ? '' : 'bg-gray-50/20'}`}>
                      {/* Category */}
                      <td className="px-5 py-4">
                        <div className="flex items-center gap-3">
                          <div className={`h-9 w-9 rounded-lg flex items-center justify-center ${meta.iconBg}`}>
                            <span className="material-symbols-outlined text-lg">{meta.icon}</span>
                          </div>
                          <div>
                            <p className="text-sm font-semibold text-primary capitalize">{key}</p>
                            <p className="text-[11px] text-text-secondary">{meta.subtitle}</p>
                          </div>
                        </div>
                      </td>
                      {/* Key Indicators */}
                      <td className="px-5 py-4">
                        <div className="flex flex-wrap gap-1.5">
                          {meta.indicators.map((ind) => (
                            <span key={ind}
                              className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-medium bg-gray-100 text-text-secondary border border-border-light">
                              {ind}
                            </span>
                          ))}
                        </div>
                      </td>
                      {/* Weight */}
                      <td className="px-5 py-4 text-center">
                        <span className="text-sm font-semibold text-primary">{meta.weight}</span>
                      </td>
                      {/* Score */}
                      <td className="px-5 py-4 text-center">
                        <span className={`inline-flex items-center justify-center min-w-[3rem] px-2.5 py-1 rounded-lg text-sm font-bold ${sc.bg} ${sc.text} ring-1 ${sc.ring}`}>
                          {score}
                        </span>
                      </td>
                      {/* Status */}
                      <td className="px-5 py-4 text-center">
                        <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${sc.bg} ${sc.text}`}>
                          {sc.label}
                        </span>
                      </td>
                      {/* Action */}
                      <td className="px-5 py-4 text-center">
                        <button className="h-8 w-8 inline-flex items-center justify-center rounded-lg hover:bg-gray-100 text-text-secondary transition">
                          <span className="material-symbols-outlined text-lg">chevron_right</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
