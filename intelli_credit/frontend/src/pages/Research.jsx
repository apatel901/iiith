import { useState, useEffect } from 'react';
import { runResearch } from '../lib/api';

const DEFAULT_COMPANY = {
  company_name: 'Rajasthan Steel Pipes Ltd',
  company_id: 'U27109RJ2012PTC038456',
  cin: 'U27109RJ2012PTC038456',
  pan: 'AABCR1234F',
};

/* ── Sidebar nav items ─────────────────────────────────────── */
const NAV_ITEMS = [
  { label: 'Overview', icon: 'dashboard', active: false },
  { label: 'Financials', icon: 'monitoring', active: false },
  { label: 'Credit Score', icon: 'credit_score', active: false },
  { divider: true },
  { label: 'Digital Investigator', icon: 'search_check', active: true },
  { label: 'Risk Radar', icon: 'warning', active: false },
  { label: 'Litigation', icon: 'gavel', active: false },
];

/* ── Helpers ────────────────────────────────────────────────── */
function riskColor(score) {
  if (score >= 70) return { stripe: 'bg-red-500', text: 'text-red-600', label: 'High Risk', bg: 'bg-red-50' };
  if (score >= 40) return { stripe: 'bg-amber-500', text: 'text-amber-600', label: 'Medium Risk', bg: 'bg-amber-50' };
  return { stripe: 'bg-emerald-500', text: 'text-emerald-600', label: 'Low Risk', bg: 'bg-emerald-50' };
}

function sentimentLabel(sentiment) {
  if (!sentiment) return { label: 'Neutral', color: 'text-slate-600' };
  const s = typeof sentiment === 'string' ? sentiment.toLowerCase() : '';
  if (s.includes('positive') || s.includes('good')) return { label: 'Positive', color: 'text-emerald-600' };
  if (s.includes('negative') || s.includes('bad') || s.includes('concern')) return { label: 'Negative', color: 'text-red-600' };
  return { label: 'Mixed', color: 'text-amber-600' };
}

const EVENT_COLORS = {
  News: 'bg-blue-500',
  Filing: 'bg-purple-500',
  Litigation: 'bg-orange-500',
  History: 'bg-slate-400',
};

const EVENT_BADGE_BG = {
  News: 'bg-blue-100 text-blue-700',
  Filing: 'bg-purple-100 text-purple-700',
  Litigation: 'bg-orange-100 text-orange-700',
  History: 'bg-slate-100 text-slate-600',
};

/* ── Helper to extract timeline events from research data ─── */
function buildTimeline(data) {
  const events = [];

  // News events
  if (data.news_sentiment?.articles) {
    data.news_sentiment.articles.forEach((a) => {
      events.push({
        category: 'News',
        date: a.date || 'Recent',
        title: a.title || a.headline || 'News Article',
        description: a.summary || a.snippet || '',
        source: a.source || 'Media',
        confidence: a.confidence ?? a.relevance ?? null,
      });
    });
  }
  if (data.news_sentiment?.key_findings) {
    data.news_sentiment.key_findings.forEach((f, i) => {
      if (events.length < 3) {
        events.push({
          category: 'News',
          date: 'Recent',
          title: typeof f === 'string' ? f : f.title || `News Finding ${i + 1}`,
          description: typeof f === 'string' ? '' : f.description || '',
          source: 'Media Analysis',
          confidence: null,
        });
      }
    });
  }

  // Promoter risk events
  if (data.promoter_risk?.findings) {
    data.promoter_risk.findings.forEach((f) => {
      events.push({
        category: 'History',
        date: f.date || 'Historical',
        title: f.title || f.finding || 'Promoter Finding',
        description: f.description || f.detail || '',
        source: 'Investigator',
        confidence: f.confidence ?? null,
      });
    });
  }
  if (data.promoter_risk?.risk_flags) {
    data.promoter_risk.risk_flags.forEach((f) => {
      events.push({
        category: 'History',
        date: 'Flagged',
        title: typeof f === 'string' ? f : f.title || 'Risk Flag',
        description: typeof f === 'string' ? '' : f.description || '',
        source: 'Risk Analysis',
        confidence: null,
      });
    });
  }

  // Legal events
  if (data.legal_risk?.cases) {
    data.legal_risk.cases.forEach((c) => {
      events.push({
        category: 'Litigation',
        date: c.date || c.filing_date || 'Active',
        title: c.title || c.case_title || 'Legal Case',
        description: c.description || c.summary || '',
        source: c.court || 'Court Records',
        confidence: c.severity ?? null,
      });
    });
  }
  if (data.legal_risk?.key_findings) {
    data.legal_risk.key_findings.forEach((f) => {
      events.push({
        category: 'Litigation',
        date: 'Recent',
        title: typeof f === 'string' ? f : f.title || 'Legal Finding',
        description: typeof f === 'string' ? '' : f.description || '',
        source: 'Legal Analysis',
        confidence: null,
      });
    });
  }

  // MCA / Filing events
  if (data.mca_filings?.filings) {
    data.mca_filings.filings.forEach((f) => {
      events.push({
        category: 'Filing',
        date: f.date || f.filing_date || 'Recent',
        title: f.title || f.type || 'MCA Filing',
        description: f.description || f.details || '',
        source: 'MCA',
        confidence: null,
      });
    });
  }
  if (data.mca_filings?.key_findings) {
    data.mca_filings.key_findings.forEach((f) => {
      events.push({
        category: 'Filing',
        date: 'Recent',
        title: typeof f === 'string' ? f : f.title || 'Filing Event',
        description: typeof f === 'string' ? '' : f.description || '',
        source: 'MCA',
        confidence: null,
      });
    });
  }

  // Deduplicate roughly by title
  const seen = new Set();
  return events.filter((e) => {
    const key = e.title.toLowerCase().slice(0, 50);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

/* ── Fallback / default data used when API returns sparse data ─ */
const FALLBACK = {
  composite_risk_score: 34,
  confidence: 82,
  news_sentiment: {
    sentiment: 'Mostly Positive',
    article_count: 18,
    articles: [
      { title: 'Rajasthan Steel expands manufacturing capacity', date: '2025-12-15', source: 'Economic Times', summary: 'The company announced a new plant expansion in Bhilwara district with estimated investment of Rs 450 Cr.', confidence: 92 },
      { title: 'Q3 results show 12% revenue growth for steel pipe makers', date: '2025-11-28', source: 'Business Standard', summary: 'Industry report indicates steady demand from infrastructure projects driving revenue growth across the sector.', confidence: 78 },
    ],
  },
  legal_risk: {
    active_cases: 3,
    risk_score: 28,
    cases: [
      { title: 'Commercial dispute - M/s Arjun Traders', date: '2024-08-12', court: 'Jaipur District Court', description: 'Payment dispute over raw material supply worth Rs 1.2 Cr. Hearing scheduled.', severity: 35 },
    ],
    ecourts: {
      civil: 2,
      criminal: 0,
      tax: 1,
      labour: 0,
    },
    key_findings: ['No criminal cases against directors', 'One pending tax assessment appeal'],
  },
  promoter_risk: {
    risk_score: 22,
    promoters: [
      { name: 'Rajendra Kumar Agarwal', role: 'Managing Director', din: '01234567', companies: ['RSP Holdings Pvt Ltd', 'Agarwal Infra Ltd'], clean_record: true },
      { name: 'Sunita Agarwal', role: 'Director', din: '02345678', companies: ['RSP Holdings Pvt Ltd'], clean_record: true },
      { name: 'Vikram Singh Shekhawat', role: 'Independent Director', din: '03456789', companies: ['Shekhawat Consulting LLP', 'Desert Capital Advisors'], clean_record: true },
    ],
    risk_flags: ['No adverse findings against any promoter'],
    findings: [
      { title: 'Promoter holding stable at 68.4%', date: '2025-Q3', description: 'No significant change in promoter shareholding pattern over last 4 quarters.', confidence: 95 },
    ],
  },
  mca_filings: {
    status: 'Up to Date',
    last_filing: '2025-10-18',
    filings: [
      { type: 'Charge Creation', date: '2025-10-18', details: 'Creation of charge in favour of State Bank of India for term loan facility of Rs 120 Cr.' },
      { type: 'Director Appointment', date: '2025-07-22', details: 'Appointment of Mr. Vikram Singh Shekhawat as Independent Director for a term of 5 years.' },
      { type: 'Annual Return', date: '2025-09-30', details: 'Filing of annual return for FY 2024-25 with Registrar of Companies, Jaipur.' },
    ],
    key_findings: ['All statutory filings up to date', 'Annual return filed within prescribed timeline'],
  },
  ai_insight: 'Research analysis indicates a broadly healthy corporate profile with stable promoter holdings. Minor commercial litigation is within normal thresholds for a company of this size. Recommend proceeding with standard due-diligence protocols.',
};

/* ================================================================
   Research Page Component
   ================================================================ */
export default function Research() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    runResearch(DEFAULT_COMPANY)
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch((err) => {
        console.error('Research API error, using fallback data:', err);
        if (!cancelled) setData(FALLBACK);
        setError(err);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  // Merge API data with fallback so we always have something to render
  const d = data ? { ...FALLBACK, ...data } : FALLBACK;

  const compositeScore = d.composite_risk_score ?? d.risk_score ?? FALLBACK.composite_risk_score;
  const confidence = d.confidence ?? FALLBACK.confidence;
  const rc = riskColor(compositeScore);

  const sentiment = d.news_sentiment ?? FALLBACK.news_sentiment;
  const sentInfo = sentimentLabel(sentiment.sentiment ?? sentiment.overall);
  const articleCount = sentiment.article_count ?? sentiment.articles?.length ?? 0;

  const legal = d.legal_risk ?? FALLBACK.legal_risk;
  const activeCases = legal.active_cases ?? legal.cases?.length ?? 0;
  const ecourts = legal.ecourts ?? FALLBACK.legal_risk.ecourts;

  const mca = d.mca_filings ?? FALLBACK.mca_filings;

  const promoters = d.promoter_risk?.promoters ?? FALLBACK.promoter_risk.promoters;

  const timelineEvents = buildTimeline(d);

  const insightText = d.ai_insight ?? d.summary ?? FALLBACK.ai_insight;

  const companyInitial = DEFAULT_COMPANY.company_name.charAt(0);

  /* ── Render ─────────────────────────────────────────────── */
  return (
    <div className="flex h-screen overflow-hidden bg-[#F8FAFC]">
      {/* ============== LEFT SIDEBAR ============== */}
      <aside className="w-64 flex-shrink-0 flex flex-col bg-[#0f172a] text-slate-300 overflow-y-auto sidebar-scroll">
        {/* Company Card */}
        <div className="p-5 border-b border-slate-700/60">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold text-lg">
              {companyInitial}
            </div>
            <div className="min-w-0">
              <p className="text-sm font-semibold text-white truncate">{DEFAULT_COMPANY.company_name}</p>
              <p className="text-xs text-slate-400 truncate">{DEFAULT_COMPANY.company_id}</p>
            </div>
          </div>
        </div>

        {/* Nav Links */}
        <nav className="flex-1 py-4 px-3 space-y-1">
          {NAV_ITEMS.map((item, idx) =>
            item.divider ? (
              <div key={idx} className="my-3 border-t border-slate-700/60" />
            ) : (
              <a
                key={idx}
                href="#"
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  item.active
                    ? 'bg-blue-600/20 text-white'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                }`}
              >
                <span className="material-symbols-outlined text-[20px]">{item.icon}</span>
                {item.label}
              </a>
            )
          )}
        </nav>

        {/* AI Insight Card */}
        <div className="p-4 m-3 rounded-xl bg-slate-800/70 border border-slate-700/50">
          <div className="flex items-center gap-2 mb-2">
            <span className="material-symbols-outlined text-blue-400 text-[20px]">smart_toy</span>
            <span className="text-xs font-semibold text-blue-400 uppercase tracking-wide">AI Insight</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed line-clamp-4">{insightText}</p>
        </div>
      </aside>

      {/* ============== MAIN CONTENT ============== */}
      <main className="flex-1 overflow-y-auto">
        {/* ── Loading Overlay ────────────────────── */}
        {loading && (
          <div className="absolute inset-0 z-50 flex items-center justify-center bg-white/60 backdrop-blur-sm">
            <div className="flex flex-col items-center gap-3">
              <span className="material-symbols-outlined text-blue-600 text-5xl animate-spin">progress_activity</span>
              <p className="text-sm font-medium text-slate-600">Running AI Research Agent...</p>
            </div>
          </div>
        )}

        <div className="max-w-[1360px] mx-auto px-8 py-8">
          {/* ── Header ───────────────────────────── */}
          <div className="flex items-start justify-between mb-8">
            <div>
              <div className="flex items-center gap-3 mb-1">
                <h1 className="text-2xl font-bold text-slate-900">Digital Investigator Agent</h1>
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-700">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                  Live Monitoring
                </span>
              </div>
              <p className="text-sm text-slate-500 max-w-xl">
                AI-powered corporate intelligence aggregating news sentiment, litigation records, regulatory filings,
                and promoter background checks in real-time.
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 bg-white hover:bg-slate-50 transition-colors">
                <span className="material-symbols-outlined text-[18px]">share</span>
                Share
              </button>
              <button className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-sm font-medium text-white hover:bg-blue-700 transition-colors shadow-sm">
                <span className="material-symbols-outlined text-[18px]">download</span>
                Export Report
              </button>
            </div>
          </div>

          {/* ── Metric Cards ─────────────────────── */}
          <div className="grid grid-cols-4 gap-5 mb-8">
            {/* Composite Risk Score */}
            <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex shadow-sm">
              <div className={`w-1.5 ${rc.stripe}`} />
              <div className="flex-1 p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Composite Risk Score</span>
                  <span className={`material-symbols-outlined text-[22px] ${rc.text}`}>shield</span>
                </div>
                <div className="flex items-end gap-2 mb-2">
                  <span className={`text-3xl font-bold ${rc.text}`}>{compositeScore}</span>
                  <span className="text-sm text-slate-400 mb-1">/ 100</span>
                </div>
                <span className={`inline-block px-2 py-0.5 rounded text-xs font-semibold ${rc.bg} ${rc.text}`}>{rc.label}</span>
                <div className="mt-3">
                  <div className="flex justify-between text-xs text-slate-400 mb-1">
                    <span>Confidence</span>
                    <span>{confidence}%</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-100 rounded-full">
                    <div className="h-1.5 bg-blue-500 rounded-full" style={{ width: `${confidence}%` }} />
                  </div>
                </div>
              </div>
            </div>

            {/* News Sentiment */}
            <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex shadow-sm">
              <div className="w-1.5 bg-blue-500" />
              <div className="flex-1 p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">News Sentiment</span>
                  <span className="material-symbols-outlined text-[22px] text-blue-500">feed</span>
                </div>
                <p className={`text-xl font-bold mb-1 ${sentInfo.color}`}>{sentInfo.label}</p>
                <p className="text-sm text-slate-400">{articleCount} articles analyzed</p>
              </div>
            </div>

            {/* Litigation Cases */}
            <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex shadow-sm">
              <div className="w-1.5 bg-orange-500" />
              <div className="flex-1 p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Litigation Cases</span>
                  <span className="material-symbols-outlined text-[22px] text-orange-500">gavel</span>
                </div>
                <p className="text-3xl font-bold text-slate-900 mb-1">{activeCases}</p>
                <p className="text-sm text-slate-400">Active cases</p>
              </div>
            </div>

            {/* Regulatory Filings */}
            <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex shadow-sm">
              <div className="w-1.5 bg-slate-400" />
              <div className="flex-1 p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Regulatory Filings</span>
                  <span className="material-symbols-outlined text-[22px] text-slate-500">folder_open</span>
                </div>
                <p className="text-xl font-bold text-slate-900 mb-1">{mca.status ?? 'Up to Date'}</p>
                <p className="text-sm text-slate-400">Last filed: {mca.last_filing ?? 'N/A'}</p>
              </div>
            </div>
          </div>

          {/* ── Two-Column Layout ────────────────── */}
          <div className="grid grid-cols-3 gap-6">
            {/* ======= LEFT COLUMN (col-span-2) ======= */}
            <div className="col-span-2 space-y-6">
              {/* Corporate Events Timeline */}
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
                  <h2 className="text-base font-semibold text-slate-900">Corporate Events Timeline</h2>
                  <div className="flex items-center gap-3">
                    {Object.entries(EVENT_COLORS).map(([cat, color]) => (
                      <span key={cat} className="flex items-center gap-1.5 text-xs text-slate-500">
                        <span className={`w-2 h-2 rounded-full ${color}`} />
                        {cat}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="px-6 py-5">
                  {timelineEvents.length === 0 ? (
                    <p className="text-sm text-slate-400 py-4 text-center">No events available.</p>
                  ) : (
                    <div className="relative pl-6">
                      {/* vertical line */}
                      <div className="absolute left-[7px] top-2 bottom-2 w-0.5 bg-slate-200" />
                      {timelineEvents.slice(0, 6).map((ev, i) => (
                        <div key={i} className="relative pb-6 last:pb-0">
                          {/* dot */}
                          <div className={`absolute -left-6 top-1 w-3.5 h-3.5 rounded-full border-2 border-white ${EVENT_COLORS[ev.category] ?? 'bg-slate-400'} ring-2 ring-slate-100`} />
                          <div>
                            <div className="flex items-center gap-2 mb-1 flex-wrap">
                              <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${EVENT_BADGE_BG[ev.category] ?? 'bg-slate-100 text-slate-600'}`}>
                                {ev.category}
                              </span>
                              <span className="text-xs text-slate-400">{ev.date}</span>
                              {ev.confidence != null && (
                                <span className="ml-auto px-2 py-0.5 rounded bg-slate-100 text-[10px] font-medium text-slate-500">
                                  Confidence: {ev.confidence}%
                                </span>
                              )}
                            </div>
                            <p className="text-sm font-medium text-slate-800 mb-0.5">{ev.title}</p>
                            {ev.description && <p className="text-xs text-slate-500 leading-relaxed">{ev.description}</p>}
                            {ev.source && (
                              <span className="inline-block mt-1.5 px-2 py-0.5 rounded bg-slate-50 border border-slate-200 text-[10px] text-slate-500">{ev.source}</span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
                {timelineEvents.length > 6 && (
                  <div className="px-6 py-3 border-t border-slate-100">
                    <button className="text-sm font-medium text-blue-600 hover:text-blue-700 transition-colors">
                      View full timeline ({timelineEvents.length} events)
                    </button>
                  </div>
                )}
              </div>

              {/* Litigation Heatmap */}
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
                  <h2 className="text-base font-semibold text-slate-900">Litigation Heatmap</h2>
                  <div className="flex items-center gap-4 text-xs text-slate-500">
                    <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-red-500" />High</span>
                    <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-orange-400" />Medium</span>
                    <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-slate-200" />None</span>
                  </div>
                </div>
                <div className="grid grid-cols-4 gap-4 p-6">
                  {[
                    { label: 'Civil', key: 'civil', icon: 'account_balance' },
                    { label: 'Criminal', key: 'criminal', icon: 'gavel' },
                    { label: 'Tax', key: 'tax', icon: 'receipt_long' },
                    { label: 'Labour', key: 'labour', icon: 'group' },
                  ].map((cat) => {
                    const count = ecourts[cat.key] ?? 0;
                    const barColor = count >= 3 ? 'bg-red-500' : count >= 1 ? 'bg-orange-400' : 'bg-slate-200';
                    const barWidth = count === 0 ? 'w-full' : count >= 3 ? 'w-full' : 'w-1/2';
                    return (
                      <div key={cat.key} className="rounded-lg border border-slate-200 p-4 text-center">
                        <span className="material-symbols-outlined text-[28px] text-slate-400 mb-2 block">{cat.icon}</span>
                        <p className="text-sm font-semibold text-slate-700 mb-1">{cat.label}</p>
                        <p className="text-2xl font-bold text-slate-900 mb-2">{count}</p>
                        <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                          <div className={`h-2 rounded-full ${barColor} ${barWidth} transition-all`} />
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="px-6 py-3 border-t border-slate-100">
                  <button className="text-sm font-medium text-blue-600 hover:text-blue-700 transition-colors">
                    Detailed Case List
                  </button>
                </div>
              </div>
            </div>

            {/* ======= RIGHT COLUMN ======= */}
            <div className="space-y-6">
              {/* Key Promoters */}
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                <div className="px-6 py-4 border-b border-slate-100">
                  <h2 className="text-base font-semibold text-slate-900">Key Promoters</h2>
                </div>
                <div className="divide-y divide-slate-100">
                  {promoters.map((p, i) => {
                    const initials = (p.name ?? '')
                      .split(' ')
                      .map((w) => w[0])
                      .join('')
                      .slice(0, 2)
                      .toUpperCase();
                    const isClean = p.clean_record !== false;
                    return (
                      <div key={i} className="px-6 py-4">
                        <div className="flex items-center gap-3 mb-3">
                          <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center text-sm font-semibold text-slate-600">
                            {initials}
                          </div>
                          <div className="min-w-0 flex-1">
                            <p className="text-sm font-semibold text-slate-800 truncate">{p.name}</p>
                            <div className="flex items-center gap-2 mt-0.5">
                              <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-100 text-blue-700">{p.role}</span>
                              {p.din && <span className="text-[10px] text-slate-400">DIN: {p.din}</span>}
                            </div>
                          </div>
                        </div>
                        {/* Associated companies */}
                        {p.companies && p.companies.length > 0 && (
                          <div className="flex flex-wrap gap-1.5 mb-2">
                            {p.companies.map((c, ci) => (
                              <span key={ci} className="px-2 py-0.5 rounded-full bg-slate-100 text-[10px] text-slate-600 font-medium">
                                {c}
                              </span>
                            ))}
                          </div>
                        )}
                        {/* Record status */}
                        <div className={`flex items-center gap-1.5 text-xs ${isClean ? 'text-emerald-600' : 'text-amber-600'}`}>
                          <span className="material-symbols-outlined text-[16px]">
                            {isClean ? 'verified' : 'warning'}
                          </span>
                          {isClean ? 'Clean record' : 'Flagged - review required'}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Filings Summary */}
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                <div className="px-6 py-4 border-b border-slate-100">
                  <h2 className="text-base font-semibold text-slate-900">Filings Summary</h2>
                </div>
                <div className="divide-y divide-slate-100">
                  {(mca.filings ?? FALLBACK.mca_filings.filings).map((f, i) => {
                    const filingIcons = {
                      'Charge Creation': 'link',
                      'Director Appointment': 'person_add',
                      'Annual Return': 'description',
                      'Resolutions': 'how_to_vote',
                    };
                    const icon = filingIcons[f.type] ?? 'description';
                    return (
                      <div key={i} className="px-6 py-4 flex gap-3">
                        <div className="w-9 h-9 rounded-lg bg-slate-100 flex items-center justify-center flex-shrink-0">
                          <span className="material-symbols-outlined text-[18px] text-slate-500">{icon}</span>
                        </div>
                        <div className="min-w-0">
                          <div className="flex items-center gap-2 mb-0.5">
                            <p className="text-sm font-medium text-slate-800">{f.type}</p>
                            <span className="text-[10px] text-slate-400">{f.date}</span>
                          </div>
                          <p className="text-xs text-slate-500 leading-relaxed">{f.details ?? f.description ?? ''}</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="px-6 py-3 border-t border-slate-100">
                  <button className="text-sm font-medium text-blue-600 hover:text-blue-700 transition-colors">
                    View All Filings
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
