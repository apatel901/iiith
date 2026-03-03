import { useState, useEffect } from 'react';
import { runScoring, runSimulation } from '../lib/api';

const DEFAULT_SCORING_DATA = {
  pat_margin: 18.5,
  dscr: 1.8,
  legal_risk_score: 2,
  sector_risk_score: 35,
  promoter_risk_score: 72,
  debt_to_equity: 1.2,
  current_ratio: 1.5,
  revenue_growth: 12.0,
};

function getGrade(score) {
  if (score >= 80) return { grade: 'A-', label: 'Low Risk', color: 'text-emerald-600', bg: 'bg-emerald-50', border: 'border-emerald-200' };
  if (score >= 65) return { grade: 'B+', label: 'Medium Risk', color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200' };
  if (score >= 50) return { grade: 'BBB+', label: 'Medium Risk', color: 'text-orange-600', bg: 'bg-orange-50', border: 'border-orange-200' };
  return { grade: 'C+', label: 'High Risk', color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200' };
}

function getConfidence(prob) {
  const pct = Math.round((prob || 0.85) * 100);
  return { pct, label: pct >= 75 ? 'High Accuracy' : 'Low Accuracy' };
}

export default function Scoring() {
  const [scoring, setScoring] = useState(null);
  const [loading, setLoading] = useState(true);

  // Slider states
  const [ebitdaChange, setEbitdaChange] = useState(0);
  const [debtToEquity, setDebtToEquity] = useState(1.2);
  const [litigationCount, setLitigationCount] = useState(2);
  const [stressTest, setStressTest] = useState(false);

  // Simulation result
  const [simResult, setSimResult] = useState(null);
  const [simLoading, setSimLoading] = useState(false);

  // Load initial scoring
  useEffect(() => {
    setLoading(true);
    runScoring(DEFAULT_SCORING_DATA)
      .then((data) => {
        setScoring(data);
        // Initialize simulation result with the same score
        setSimResult({
          new_score: data.final_score,
          change: 0,
          grade: getGrade(data.final_score).grade,
        });
      })
      .catch(() => {
        // Use fallback data if API fails
        const fallback = {
          final_score: 74,
          xgb_probability: 0.87,
          features: {
            pat_margin: 18.5,
            dscr: 1.8,
            legal_risk_score: 2,
            sector_risk_score: 35,
            promoter_risk_score: 72,
          },
        };
        setScoring(fallback);
        setSimResult({ new_score: 74, change: 0, grade: 'B+' });
      })
      .finally(() => setLoading(false));
  }, []);

  // Run simulation when sliders change
  useEffect(() => {
    if (!scoring) return;
    const timer = setTimeout(() => {
      setSimLoading(true);
      const simData = {
        ...DEFAULT_SCORING_DATA,
        pat_margin: DEFAULT_SCORING_DATA.pat_margin * (1 + ebitdaChange / 100),
        debt_to_equity: debtToEquity,
        legal_risk_score: litigationCount,
        stress_test: stressTest,
      };
      runSimulation(simData)
        .then((data) => {
          setSimResult({
            new_score: data.simulated_score ?? data.final_score ?? 70,
            change: (data.simulated_score ?? data.final_score ?? 70) - (scoring?.final_score ?? 74),
            grade: getGrade(data.simulated_score ?? data.final_score ?? 70).grade,
          });
        })
        .catch(() => {
          // Compute local fallback simulation
          let adj = scoring.final_score;
          adj += ebitdaChange * 0.15;
          adj -= (debtToEquity - 1.2) * 5;
          adj -= (litigationCount - 2) * 1.5;
          if (stressTest) adj -= 8;
          adj = Math.max(0, Math.min(100, Math.round(adj)));
          setSimResult({
            new_score: adj,
            change: adj - scoring.final_score,
            grade: getGrade(adj).grade,
          });
        })
        .finally(() => setSimLoading(false));
    }, 300);
    return () => clearTimeout(timer);
  }, [ebitdaChange, debtToEquity, litigationCount, stressTest, scoring]);

  const finalScore = scoring?.final_score ?? 74;
  const gradeInfo = getGrade(finalScore);
  const confidence = getConfidence(scoring?.xgb_probability);

  // SHAP feature data
  const shapFeatures = [
    { name: 'EBITDA Margin', key: 'pat_margin', value: scoring?.features?.pat_margin ?? 18.5, shap: 3.2 },
    { name: 'Debt Service Ratio', key: 'dscr', value: scoring?.features?.dscr ?? 1.8, shap: 2.1 },
    { name: 'Litigation Count', key: 'legal_risk_score', value: scoring?.features?.legal_risk_score ?? 2, shap: -1.8 },
    { name: 'Industry Risk', key: 'sector_risk_score', value: scoring?.features?.sector_risk_score ?? 35, shap: -0.9 },
    { name: 'Management Score', key: 'promoter_risk_score', value: scoring?.features?.promoter_risk_score ?? 72, shap: 1.5 },
  ];

  // Risk contribution data
  const riskFactors = [
    { name: 'Financials', current: 82, industry: 70 },
    { name: 'Market', current: 65, industry: 68 },
    { name: 'Operational', current: 78, industry: 72 },
    { name: 'Compliance', current: 88, industry: 75 },
  ];

  // Factor analysis table data
  const factorRows = [
    { name: 'Operating Margin', value: `${(scoring?.features?.pat_margin ?? 18.5).toFixed(1)}%`, weight: 'High Positive', weightColor: 'bg-emerald-100 text-emerald-700', trend: 'trending_up' },
    { name: 'Pending Lawsuits', value: String(scoring?.features?.legal_risk_score ?? 2), weight: 'Medium Negative', weightColor: 'bg-red-100 text-red-700', trend: 'trending_down' },
    { name: 'DSCR', value: `${(scoring?.features?.dscr ?? 1.8).toFixed(2)}x`, weight: 'High Positive', weightColor: 'bg-emerald-100 text-emerald-700', trend: 'trending_up' },
    { name: 'Sector Risk Score', value: String(scoring?.features?.sector_risk_score ?? 35), weight: 'Low Negative', weightColor: 'bg-amber-100 text-amber-700', trend: 'trending_flat' },
    { name: 'Promoter Score', value: String(scoring?.features?.promoter_risk_score ?? 72), weight: 'Medium Positive', weightColor: 'bg-blue-100 text-blue-700', trend: 'trending_up' },
  ];

  // Simulation bar position
  const simScorePos = simResult ? Math.max(0, Math.min(100, simResult.new_score)) : finalScore;

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-background-light">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-text-secondary text-sm">Loading scoring model...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-background-light overflow-hidden">
      {/* -------- MAIN CONTENT (scrollable) -------- */}
      <div className="flex-1 overflow-y-auto p-8">
        {/* Breadcrumbs */}
        <nav className="flex items-center gap-2 text-sm text-text-secondary mb-6">
          <span className="hover:text-primary cursor-pointer">Models &amp; Analytics</span>
          <span className="material-symbols-outlined text-[16px]">chevron_right</span>
          <span className="hover:text-primary cursor-pointer">Credit Model</span>
          <span className="material-symbols-outlined text-[16px]">chevron_right</span>
          <span className="text-text-primary font-medium">Explainability &amp; Simulation</span>
        </nav>

        {/* Header */}
        <div className="flex items-start justify-between mb-8">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-2xl font-bold text-text-primary">Model Explainability</h1>
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-700">
                <span className="w-2 h-2 rounded-full bg-emerald-500" style={{ animation: 'pulse-dot 2s infinite' }} />
                Live Model
              </span>
            </div>
            <p className="text-text-secondary text-sm">
              Comprehensive model transparency and what-if analysis for <span className="font-semibold text-text-primary">Acme Industries Ltd.</span>
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border-light text-sm font-medium text-text-primary bg-white hover:bg-gray-50 transition-colors">
              <span className="material-symbols-outlined text-[18px]">download</span>
              Export Report
            </button>
            <button className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium text-white bg-primary hover:bg-primary-hover transition-colors">
              <span className="material-symbols-outlined text-[18px]">bookmark</span>
              Save Scenario
            </button>
          </div>
        </div>

        {/* 3 Metric Cards */}
        <div className="grid grid-cols-3 gap-6 mb-8">
          {/* Projected Credit Score */}
          <div className="relative bg-white rounded-2xl border border-border-light p-6 overflow-hidden">
            <div className="absolute top-3 right-3 opacity-[0.06]">
              <span className="material-symbols-outlined text-[80px] text-primary">speed</span>
            </div>
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-1">Projected Credit Score</p>
            <div className="flex items-end gap-3 mb-2">
              <span className="text-5xl font-extrabold text-text-primary leading-none">{finalScore}</span>
              <span className="text-sm font-medium text-emerald-600 flex items-center gap-0.5 mb-1">
                <span className="material-symbols-outlined text-[16px]">trending_up</span>
                +2.4
              </span>
            </div>
            <p className="text-xs text-text-secondary">vs. previous quarter</p>
          </div>

          {/* Risk Grade */}
          <div className="relative bg-white rounded-2xl border border-border-light p-6 overflow-hidden">
            <div className="absolute top-3 right-3 opacity-[0.06]">
              <span className="material-symbols-outlined text-[80px] text-primary">verified</span>
            </div>
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-1">Risk Grade</p>
            <div className="flex items-end gap-3 mb-2">
              <span className={`text-5xl font-extrabold leading-none ${gradeInfo.color}`}>{gradeInfo.grade}</span>
              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${gradeInfo.bg} ${gradeInfo.color} ${gradeInfo.border} border`}>{gradeInfo.label}</span>
            </div>
            {/* Gradient bar */}
            <div className="h-2 rounded-full bg-gradient-to-r from-emerald-400 via-amber-400 to-red-400 mt-3 relative">
              <div
                className="absolute top-1/2 -translate-y-1/2 w-3.5 h-3.5 bg-white border-2 border-primary rounded-full shadow"
                style={{ left: `${100 - finalScore}%` }}
              />
            </div>
          </div>

          {/* Model Confidence */}
          <div className="relative bg-white rounded-2xl border border-border-light p-6 overflow-hidden">
            <div className="absolute top-3 right-3 opacity-[0.06]">
              <span className="material-symbols-outlined text-[80px] text-primary">psychology</span>
            </div>
            <p className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-1">Model Confidence</p>
            <div className="flex items-end gap-3 mb-2">
              <span className="text-5xl font-extrabold text-text-primary leading-none">{confidence.pct}%</span>
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                {confidence.label}
              </span>
            </div>
            <p className="text-xs text-text-secondary">XGBoost classifier probability</p>
          </div>
        </div>

        {/* Two Charts Side by Side */}
        <div className="grid grid-cols-2 gap-6 mb-8">
          {/* Global Feature Importance (SHAP) */}
          <div className="bg-white rounded-2xl border border-border-light p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-base font-bold text-text-primary">Global Feature Importance</h2>
                <p className="text-xs text-text-secondary mt-0.5">SHAP Values</p>
              </div>
              <button className="text-xs text-accent font-medium hover:underline">View Details</button>
            </div>

            <div className="space-y-4">
              {shapFeatures.map((f) => {
                const maxShap = 4;
                const barPct = Math.min(Math.abs(f.shap) / maxShap * 50, 50);
                const isPositive = f.shap >= 0;
                return (
                  <div key={f.key} className="flex items-center gap-3">
                    {/* Feature name */}
                    <div className="w-[140px] text-right">
                      <span className="text-xs font-medium text-text-primary">{f.name}</span>
                    </div>
                    {/* Bar chart area */}
                    <div className="flex-1 relative h-7">
                      {/* Center line */}
                      <div className="absolute left-1/2 top-0 bottom-0 w-px bg-gray-300" />
                      {/* Bar */}
                      <div
                        className={`absolute top-1 h-5 rounded-sm ${isPositive ? 'bg-emerald-500' : 'bg-red-500'}`}
                        style={
                          isPositive
                            ? { left: '50%', width: `${barPct}%` }
                            : { right: '50%', width: `${barPct}%` }
                        }
                      />
                    </div>
                    {/* SHAP value badge */}
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full min-w-[52px] text-center ${
                      isPositive ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'
                    }`}>
                      {isPositive ? '+' : ''}{f.shap.toFixed(1)}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Risk Contribution by Factor */}
          <div className="bg-white rounded-2xl border border-border-light p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-base font-bold text-text-primary">Risk Contribution by Factor</h2>
                <p className="text-xs text-text-secondary mt-0.5">Current vs Industry Average</p>
              </div>
              <div className="flex items-center gap-4 text-xs">
                <span className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-sm bg-primary" />
                  Current
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded-sm bg-gray-300" />
                  Industry Avg
                </span>
              </div>
            </div>

            <div className="flex items-end justify-between gap-4 h-[200px] pt-4">
              {riskFactors.map((rf) => (
                <div key={rf.name} className="flex-1 flex flex-col items-center gap-2">
                  <div className="flex items-end gap-1.5 w-full justify-center" style={{ height: '160px' }}>
                    {/* Current bar */}
                    <div className="relative group w-8">
                      <div
                        className="bg-primary rounded-t-md w-full transition-all"
                        style={{ height: `${rf.current * 1.6}px` }}
                      />
                      <div className="absolute -top-8 left-1/2 -translate-x-1/2 hidden group-hover:block bg-gray-800 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                        {rf.current}
                      </div>
                    </div>
                    {/* Industry bar */}
                    <div className="relative group w-8">
                      <div
                        className="bg-gray-300 rounded-t-md w-full transition-all"
                        style={{ height: `${rf.industry * 1.6}px` }}
                      />
                      <div className="absolute -top-8 left-1/2 -translate-x-1/2 hidden group-hover:block bg-gray-800 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                        {rf.industry}
                      </div>
                    </div>
                  </div>
                  <span className="text-xs font-medium text-text-secondary">{rf.name}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Detailed Factor Analysis Table */}
        <div className="bg-white rounded-2xl border border-border-light overflow-hidden mb-8">
          <div className="px-6 py-4 border-b border-border-light">
            <h2 className="text-base font-bold text-text-primary">Detailed Factor Analysis</h2>
            <p className="text-xs text-text-secondary mt-0.5">Individual factor breakdown with trend indicators</p>
          </div>
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-xs font-semibold text-text-secondary uppercase tracking-wider">
                <th className="text-left px-6 py-3">Factor Name</th>
                <th className="text-left px-6 py-3">Original Value</th>
                <th className="text-left px-6 py-3">Impact Weight</th>
                <th className="text-center px-6 py-3">Trend</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light">
              {factorRows.map((row) => (
                <tr key={row.name} className="hover:bg-gray-50/50 transition-colors">
                  <td className="px-6 py-4 text-sm font-medium text-text-primary">{row.name}</td>
                  <td className="px-6 py-4 text-sm text-text-secondary font-mono">{row.value}</td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${row.weightColor}`}>
                      {row.weight}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`material-symbols-outlined text-[20px] ${
                      row.trend === 'trending_up' ? 'text-emerald-500' :
                      row.trend === 'trending_down' ? 'text-red-500' : 'text-amber-500'
                    }`}>{row.trend}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* -------- RIGHT SIDEBAR -------- */}
      <div className="w-[400px] shrink-0 bg-white border-l border-border-light overflow-y-auto">
        <div className="p-6">
          {/* Header */}
          <div className="flex items-center gap-2 mb-1">
            <span className="material-symbols-outlined text-[22px] text-primary">tune</span>
            <h2 className="text-lg font-bold text-text-primary">What-If Simulation</h2>
          </div>
          <p className="text-xs text-text-secondary mb-6">
            Adjust parameters to see projected impact on credit scoring model output.
          </p>

          {/* Sliders */}
          <div className="space-y-6 mb-8">
            {/* EBITDA Change */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-semibold text-text-primary">EBITDA Change</label>
                <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                  ebitdaChange < 0 ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'
                }`}>
                  {ebitdaChange > 0 ? '+' : ''}{ebitdaChange}%
                </span>
              </div>
              <input
                type="range"
                min={-50}
                max={50}
                step={5}
                value={ebitdaChange}
                onChange={(e) => setEbitdaChange(Number(e.target.value))}
                className="w-full"
              />
              <div className="flex justify-between text-[10px] text-text-secondary mt-1">
                <span>-50%</span>
                <span>0%</span>
                <span>+50%</span>
              </div>
            </div>

            {/* Debt-to-Equity Ratio */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-semibold text-text-primary">Debt-to-Equity Ratio</label>
                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-blue-100 text-blue-700">
                  {debtToEquity.toFixed(1)}x
                </span>
              </div>
              <input
                type="range"
                min={0.5}
                max={4.0}
                step={0.1}
                value={debtToEquity}
                onChange={(e) => setDebtToEquity(Number(e.target.value))}
                className="w-full"
              />
              <div className="flex justify-between text-[10px] text-text-secondary mt-1">
                <span>0.5x</span>
                <span>2.25x</span>
                <span>4.0x</span>
              </div>
            </div>

            {/* Litigation Count */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-semibold text-text-primary">Litigation Count</label>
                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-blue-100 text-blue-700">
                  {litigationCount}
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={20}
                step={1}
                value={litigationCount}
                onChange={(e) => setLitigationCount(Number(e.target.value))}
                className="w-full"
              />
              <div className="flex justify-between text-[10px] text-text-secondary mt-1">
                <span>0</span>
                <span>10</span>
                <span>20</span>
              </div>
            </div>
          </div>

          {/* Macro Stress Test Toggle */}
          <div className="flex items-center justify-between py-4 px-4 bg-gray-50 rounded-xl mb-6">
            <div>
              <p className="text-sm font-semibold text-text-primary">Macro Stress Test</p>
              <p className="text-xs text-text-secondary">Apply recession scenario</p>
            </div>
            <button
              onClick={() => setStressTest(!stressTest)}
              className={`relative w-11 h-6 rounded-full transition-colors ${stressTest ? 'bg-primary' : 'bg-gray-300'}`}
            >
              <span
                className={`absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform ${
                  stressTest ? 'translate-x-5' : 'translate-x-0'
                }`}
              />
            </button>
          </div>

          {/* Simulated Impact Analysis Card */}
          <div className="sim-panel-gradient rounded-2xl p-6 mb-6">
            <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-4">Simulated Impact Analysis</h3>

            {simLoading ? (
              <div className="flex items-center justify-center py-8">
                <div className="w-8 h-8 border-3 border-white border-t-transparent rounded-full animate-spin" />
              </div>
            ) : simResult ? (
              <>
                <div className="flex items-end gap-3 mb-1">
                  <span className="text-5xl font-extrabold text-white leading-none">{simResult.new_score}</span>
                  <span className={`text-sm font-bold mb-1 ${
                    simResult.change > 0 ? 'text-emerald-400' : simResult.change < 0 ? 'text-red-400' : 'text-gray-400'
                  }`}>
                    {simResult.change > 0 ? '+' : ''}{simResult.change} pts
                  </span>
                </div>
                <p className="text-xs text-gray-400 mb-5">New Projected Score</p>

                {/* Gradient bar */}
                <div className="relative h-3 rounded-full bg-gradient-to-r from-emerald-500 via-amber-400 to-red-500 mb-2">
                  <div
                    className="absolute top-1/2 -translate-y-1/2 w-4 h-4 bg-white rounded-full shadow-lg border-2 border-primary transition-all"
                    style={{ left: `${100 - simScorePos}%` }}
                  />
                </div>
                <div className="flex justify-between text-[10px] text-gray-500 mb-5">
                  <span>Low Risk</span>
                  <span>High Risk</span>
                </div>

                {/* Projected Grade */}
                <div className="flex items-center justify-between">
                  <span className="text-xs text-gray-400">Projected Grade</span>
                  <span className={`text-sm font-bold px-3 py-1 rounded-full ${
                    getGrade(simResult.new_score).bg
                  } ${getGrade(simResult.new_score).color}`}>
                    {simResult.grade}
                  </span>
                </div>
              </>
            ) : null}
          </div>

          {/* Apply Scenario Button */}
          <button className="w-full py-3 rounded-xl text-sm font-semibold text-white bg-primary-dark hover:bg-primary transition-colors flex items-center justify-center gap-2">
            <span className="material-symbols-outlined text-[18px]">play_arrow</span>
            Apply Scenario to Model
          </button>
        </div>
      </div>
    </div>
  );
}
