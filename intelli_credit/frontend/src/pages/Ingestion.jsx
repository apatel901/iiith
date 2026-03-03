import { useState, useRef, useEffect } from 'react';
import { uploadDocument, analyzeGST } from '../lib/api';

/* ------------------------------------------------------------------ */
/*  SVG icon helpers (inline to avoid external deps)                  */
/* ------------------------------------------------------------------ */
const IconUploadCloud = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242" /><path d="M12 12v9" /><path d="m16 16-4-4-4 4" /></svg>
);
const IconFile = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-indigo-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" /><path d="M14 2v4a2 2 0 0 0 2 2h4" /></svg>
);
const IconFilePdf = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-red-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" /><path d="M14 2v4a2 2 0 0 0 2 2h4" /><path d="M10 12h4" /><path d="M10 16h4" /></svg>
);
const IconCheck = ({ className = '' }) => (
  <svg xmlns="http://www.w3.org/2000/svg" className={`h-4 w-4 ${className}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20 6 9 17l-5-5" /></svg>
);
const IconAlertTriangle = ({ className = '' }) => (
  <svg xmlns="http://www.w3.org/2000/svg" className={`h-4 w-4 ${className}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z" /><path d="M12 9v4" /><path d="M12 17h.01" /></svg>
);
const IconAlertCircle = ({ className = '' }) => (
  <svg xmlns="http://www.w3.org/2000/svg" className={`h-5 w-5 ${className}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10" /><path d="M12 8v4" /><path d="M12 16h.01" /></svg>
);
const IconZoomIn = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" /><path d="M11 8v6" /><path d="M8 11h6" /></svg>
);
const IconZoomOut = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" /><path d="M8 11h6" /></svg>
);
const IconDownload = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="7 10 12 15 17 10" /><line x1="12" x2="12" y1="15" y2="3" /></svg>
);
const IconLoader = ({ className = '' }) => (
  <svg xmlns="http://www.w3.org/2000/svg" className={`h-4 w-4 animate-spin ${className}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 12a9 9 0 1 1-6.219-8.56" /></svg>
);
const IconClipboard = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect width="8" height="4" x="8" y="2" rx="1" ry="1" /><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /></svg>
);
const IconPlus = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M5 12h14" /><path d="M12 5v14" /></svg>
);
const IconEye = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0" /><circle cx="12" cy="12" r="3" /></svg>
);
const IconPencil = () => (
  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z" /><path d="m15 5 4 4" /></svg>
);

/* ------------------------------------------------------------------ */
/*  Component                                                         */
/* ------------------------------------------------------------------ */
export default function Ingestion() {
  /* ---- state ---- */
  const [uploadedFile, setUploadedFile] = useState(null);
  const [parsingProgress, setParsingProgress] = useState(0);
  const [isParsing, setIsParsing] = useState(false);
  const [parsedData, setParsedData] = useState(null);
  const [gstAnalysis, setGstAnalysis] = useState(null);
  const [activeTab, setActiveTab] = useState('document'); // 'document' | 'insights'
  const [zoom, setZoom] = useState(100);

  const fileInputRef = useRef(null);
  const progressTimerRef = useRef(null);

  /* ---- editable extracted fields ---- */
  const [totalAssets, setTotalAssets] = useState('$24,500,000');
  const [totalLiabilities, setTotalLiabilities] = useState('$18,200,000');
  const [netProfitMargin, setNetProfitMargin] = useState('12.4%');

  /* ---- helpers ---- */
  const simulateProgress = () => {
    setParsingProgress(0);
    setIsParsing(true);
    let p = 0;
    progressTimerRef.current = setInterval(() => {
      p += Math.random() * 12;
      if (p >= 100) {
        p = 100;
        clearInterval(progressTimerRef.current);
        setTimeout(() => setIsParsing(false), 600);
      }
      setParsingProgress(Math.min(Math.round(p), 100));
    }, 400);
  };

  useEffect(() => {
    return () => {
      if (progressTimerRef.current) clearInterval(progressTimerRef.current);
    };
  }, []);

  const handleFileSelect = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadedFile(file);
    simulateProgress();
    try {
      const data = await uploadDocument(file);
      setParsedData(data);
    } catch {
      /* graceful fallback - keep mock UI visible */
      setParsedData({ mock: true });
    }
  };

  const handleNewIngestion = async () => {
    fileInputRef.current?.click();
    try {
      const gst = await analyzeGST();
      setGstAnalysis(gst);
    } catch {
      setGstAnalysis({ mock: true });
    }
  };

  const triggerUpload = () => fileInputRef.current?.click();

  /* ---- step indicator data ---- */
  const steps = [
    { label: 'OCR Processing', done: parsingProgress >= 30 },
    { label: 'Extracting Tables', done: parsingProgress >= 60, active: parsingProgress >= 30 && parsingProgress < 60 },
    { label: 'Entity Resolution', done: parsingProgress >= 85, active: parsingProgress >= 60 && parsingProgress < 85 },
    { label: 'Risk Analysis', done: parsingProgress >= 100, active: parsingProgress >= 85 && parsingProgress < 100 },
  ];

  /* ---- recently processed sample data ---- */
  const recentDocs = [
    { name: 'Q3_Bank_Statement.pdf', type: 'Bank Statement', uploaded: '2025-01-15', status: 'Completed' },
    { name: 'GST_Returns_FY23.pdf', type: 'GST Returns', uploaded: '2025-01-14', status: 'Completed' },
    { name: 'Annual_Report_2023.pdf', type: 'Annual Report', uploaded: '2025-01-13', status: 'Completed' },
  ];

  /* ================================================================ */
  /*  RENDER                                                          */
  /* ================================================================ */
  return (
    <div className="min-h-screen bg-gray-50">
      {/* hidden file input */}
      <input ref={fileInputRef} type="file" className="hidden" accept=".pdf,.xlsx,.csv,.png,.jpg,.jpeg" onChange={handleFileSelect} />

      {/* ---- Page Header ---- */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Data Ingestion</h1>
            <p className="mt-1 text-sm text-gray-500">Upload, parse and verify financial documents with AI-powered extraction.</p>
          </div>
          <div className="flex items-center gap-3">
            <button className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition">
              <IconClipboard />
              Recent Uploads
            </button>
            <button onClick={handleNewIngestion} className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-indigo-600 border border-transparent rounded-lg hover:bg-indigo-700 transition">
              <IconPlus />
              New Ingestion
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">

        {/* ---- Progress Bar Section ---- */}
        {isParsing && (
          <section className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-4">
            {/* file name + status */}
            <div className="flex items-center gap-3">
              <IconLoader className="text-indigo-600" />
              <span className="text-sm font-medium text-gray-900">{uploadedFile?.name ?? 'document.pdf'}</span>
              <span className="text-xs text-indigo-600 font-medium">Parsing in progress...</span>
            </div>

            {/* progress bar */}
            <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
              <div
                className="h-2 rounded-full bg-indigo-600 transition-all duration-300 ease-out"
                style={{ width: `${parsingProgress}%` }}
              />
            </div>

            {/* step indicators */}
            <div className="flex items-center gap-6 flex-wrap">
              {steps.map((s) => (
                <div key={s.label} className="flex items-center gap-1.5 text-xs font-medium">
                  {s.done ? (
                    <span className="flex items-center justify-center h-5 w-5 rounded-full bg-green-100">
                      <IconCheck className="text-green-600" />
                    </span>
                  ) : s.active ? (
                    <IconLoader className="text-indigo-600" />
                  ) : (
                    <span className="flex items-center justify-center h-5 w-5 rounded-full bg-gray-100">
                      <span className="h-2 w-2 rounded-full bg-gray-300" />
                    </span>
                  )}
                  <span className={s.done ? 'text-green-700' : s.active ? 'text-indigo-700' : 'text-gray-400'}>
                    {s.label}
                  </span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* ---- Mobile tab switcher (md-hidden) ---- */}
        <div className="flex md:hidden rounded-lg border border-gray-200 overflow-hidden">
          <button onClick={() => setActiveTab('document')} className={`flex-1 py-2 text-sm font-medium text-center ${activeTab === 'document' ? 'bg-indigo-600 text-white' : 'bg-white text-gray-600'}`}>Source Document</button>
          <button onClick={() => setActiveTab('insights')} className={`flex-1 py-2 text-sm font-medium text-center ${activeTab === 'insights' ? 'bg-indigo-600 text-white' : 'bg-white text-gray-600'}`}>Extracted Insights</button>
        </div>

        {/* ---- Main Split View ---- */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

          {/* ============ LEFT PANEL - Source Document ============ */}
          <section className={`bg-white rounded-xl border border-gray-200 shadow-sm flex flex-col overflow-hidden ${activeTab !== 'document' ? 'hidden md:flex' : 'flex'}`}>
            {/* header */}
            <div className="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div className="flex items-center gap-2">
                <IconFilePdf />
                <h2 className="text-sm font-semibold text-gray-900">Source Document</h2>
              </div>
            </div>

            {/* zoom controls */}
            <div className="flex items-center justify-between px-4 py-2 bg-gray-50 border-b border-gray-200">
              <div className="flex items-center gap-1">
                <button onClick={() => setZoom((z) => Math.max(z - 10, 50))} className="p-1.5 rounded hover:bg-gray-200 text-gray-500 transition"><IconZoomOut /></button>
                <span className="text-xs text-gray-600 w-10 text-center">{zoom}%</span>
                <button onClick={() => setZoom((z) => Math.min(z + 10, 200))} className="p-1.5 rounded hover:bg-gray-200 text-gray-500 transition"><IconZoomIn /></button>
              </div>
              <button className="p-1.5 rounded hover:bg-gray-200 text-gray-500 transition"><IconDownload /></button>
            </div>

            {/* document preview area */}
            <div className="relative flex-1 overflow-auto bg-gray-100 p-6" style={{ minHeight: 520 }}>
              <div
                className="mx-auto bg-white shadow-lg rounded border border-gray-300 p-8 space-y-5"
                style={{ transform: `scale(${zoom / 100})`, transformOrigin: 'top center', maxWidth: 520 }}
              >
                {/* title */}
                <div className="text-center space-y-1">
                  <h3 className="text-lg font-bold text-gray-900 tracking-wide">ANNUAL REPORT 2023</h3>
                  <p className="text-[10px] text-gray-400 uppercase tracking-widest">Consolidated Financial Statements</p>
                </div>

                {/* balance sheet table */}
                <div className="border border-gray-200 rounded overflow-hidden text-xs">
                  <div className="grid grid-cols-2">
                    {/* assets column */}
                    <div className="border-r border-gray-200">
                      <div className="bg-gray-700 text-white px-3 py-2 font-semibold text-[11px]">Assets</div>
                      <div className="px-3 py-1.5 border-b border-gray-100 font-semibold text-gray-800">Total Assets <span className="float-right">$24,500,000</span></div>
                      <div className="px-3 py-1.5 border-b border-gray-100 text-gray-600 pl-5">Current Assets <span className="float-right">$12,300,000</span></div>
                      <div className="px-3 py-1.5 border-b border-gray-100 text-gray-600 pl-5">Fixed Assets <span className="float-right">$8,700,000</span></div>
                      <div className="px-3 py-1.5 bg-blue-50 border-l-4 border-blue-500 text-blue-800 pl-5 font-medium">
                        Investments <span className="float-right">$3,500,000</span>
                      </div>
                    </div>
                    {/* liabilities column */}
                    <div>
                      <div className="bg-gray-700 text-white px-3 py-2 font-semibold text-[11px]">Liabilities &amp; Equity</div>
                      <div className="px-3 py-1.5 border-b border-gray-100 font-semibold text-gray-800">Liabilities <span className="float-right">$18,200,000</span></div>
                      <div className="px-3 py-1.5 border-b border-gray-100 text-gray-600 pl-5">Current Liab. <span className="float-right">$6,100,000</span></div>
                      <div className="px-3 py-1.5 bg-blue-50 border-l-4 border-blue-500 text-blue-800 pl-5 font-medium">
                        Long-term Debt <span className="float-right">$12,100,000</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* lorem ipsum placeholder text */}
                <div className="text-[9px] leading-relaxed text-gray-400 space-y-2">
                  <p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed auctor massa vitae nulla efficitur, at varius purus condimentum. Nullam eget arcu eget nunc tincidunt aliquam.</p>
                  <p>Praesent vehicula justo vel bibendum fermentum. Integer nec tortor in libero sagittis fringilla vel eget mauris. Cras non sem ac lectus posuere gravida.</p>
                </div>
              </div>

              {/* floating upload button */}
              <button
                onClick={triggerUpload}
                className="absolute bottom-5 right-5 h-12 w-12 flex items-center justify-center rounded-full bg-indigo-600 text-white shadow-lg hover:bg-indigo-700 transition"
                title="Upload document"
              >
                <IconUploadCloud />
              </button>
            </div>
          </section>

          {/* ============ RIGHT PANEL - Extracted Insights ============ */}
          <section className={`bg-white rounded-xl border border-gray-200 shadow-sm flex flex-col overflow-hidden ${activeTab !== 'insights' ? 'hidden md:flex' : 'flex'}`}>
            {/* header */}
            <div className="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div className="flex items-center gap-3">
                <h2 className="text-sm font-semibold text-gray-900">Extracted Insights</h2>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  AI Confidence Score: 92%
                </span>
              </div>
              <button className="inline-flex items-center gap-1.5 text-xs font-medium text-indigo-600 hover:text-indigo-800 transition">
                <IconPencil />
                Edit All
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-5 space-y-6">

              {/* -- Key Financials -- */}
              <div className="space-y-3">
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Key Financials</h3>

                {/* Total Assets */}
                <div className="flex items-center gap-3">
                  <label className="w-36 text-sm text-gray-600">Total Assets</label>
                  <div className="relative flex-1">
                    <input
                      type="text"
                      value={totalAssets}
                      onChange={(e) => setTotalAssets(e.target.value)}
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 pr-8"
                    />
                    <span className="absolute right-2.5 top-1/2 -translate-y-1/2">
                      <IconCheck className="text-green-500" />
                    </span>
                  </div>
                  <span className="hidden sm:inline text-[10px] text-green-600 font-medium whitespace-nowrap">High confidence</span>
                </div>

                {/* Total Liabilities */}
                <div className="flex items-center gap-3">
                  <label className="w-36 text-sm text-gray-600">Total Liabilities</label>
                  <div className="relative flex-1">
                    <input
                      type="text"
                      value={totalLiabilities}
                      onChange={(e) => setTotalLiabilities(e.target.value)}
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 pr-8"
                    />
                    <span className="absolute right-2.5 top-1/2 -translate-y-1/2">
                      <IconCheck className="text-green-500" />
                    </span>
                  </div>
                  <span className="hidden sm:inline text-[10px] text-green-600 font-medium whitespace-nowrap">High confidence</span>
                </div>

                {/* Net Profit Margin */}
                <div className="flex items-center gap-3">
                  <label className="w-36 text-sm text-gray-600">Net Profit Margin</label>
                  <div className="relative flex-1">
                    <input
                      type="text"
                      value={netProfitMargin}
                      onChange={(e) => setNetProfitMargin(e.target.value)}
                      className="w-full rounded-lg border border-amber-400 px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-amber-400 focus:border-amber-400 pr-8 bg-amber-50"
                    />
                    <span className="absolute right-2.5 top-1/2 -translate-y-1/2">
                      <IconAlertTriangle className="text-amber-500" />
                    </span>
                  </div>
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-amber-100 text-amber-800 whitespace-nowrap">Low confidence</span>
                </div>
              </div>

              {/* -- Detected Discrepancies -- */}
              <div className="rounded-lg bg-red-50 border border-red-200 p-4 space-y-3">
                <div className="flex items-start gap-3">
                  <IconAlertCircle className="text-red-500 mt-0.5 shrink-0" />
                  <div className="space-y-1">
                    <p className="text-sm font-semibold text-red-800">Mismatch in Summation</p>
                    <p className="text-xs text-red-600 leading-relaxed">
                      The reported subtotals for Current Assets and Fixed Assets do not add up to the stated Total Assets figure. The discrepancy is approximately $500,000.
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2 pl-8">
                  <button className="px-3 py-1.5 text-xs font-medium text-gray-600 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition">Ignore</button>
                  <button className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium text-red-700 bg-white border border-red-300 rounded-lg hover:bg-red-50 transition">
                    <IconEye />
                    Review in Doc
                  </button>
                </div>
              </div>

              {/* -- Metadata -- */}
              <div className="space-y-2">
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Metadata</h3>
                <div className="flex flex-wrap gap-2">
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-indigo-100 text-indigo-700">FY 2023</span>
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">English</span>
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">USD</span>
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">INR</span>
                </div>
              </div>
            </div>

            {/* bottom action bar */}
            <div className="flex items-center justify-end gap-3 px-5 py-4 border-t border-gray-200 bg-gray-50">
              <button className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition">Discard</button>
              <button className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 transition">Approve &amp; Save</button>
            </div>
          </section>
        </div>

        {/* ---- Recently Processed Documents ---- */}
        <section className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
          <div className="px-5 py-4 border-b border-gray-200">
            <h2 className="text-sm font-semibold text-gray-900">Recently Processed Documents</h2>
          </div>

          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200 text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Document Name</th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Type</th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Uploaded</th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Action</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {recentDocs.map((doc) => (
                  <tr key={doc.name} className="hover:bg-gray-50 transition">
                    <td className="px-5 py-3 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        <IconFile />
                        <span className="font-medium text-gray-900">{doc.name}</span>
                      </div>
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap text-gray-600">{doc.type}</td>
                    <td className="px-5 py-3 whitespace-nowrap text-gray-500">{doc.uploaded}</td>
                    <td className="px-5 py-3 whitespace-nowrap">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">{doc.status}</span>
                    </td>
                    <td className="px-5 py-3 whitespace-nowrap">
                      <button className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:text-indigo-800 transition">
                        <IconEye />
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}
