import { useEffect, useState } from "react";
import { analyzePortfolio, approveSession, fetchSamplePortfolio } from "./api";
import { Dashboard } from "./components/Dashboard";
import { ReportPanel } from "./components/ReportPanel";
import { RiskCharts } from "./components/RiskCharts";
import { TraceViewer } from "./components/TraceViewer";
import type { AnalyzeResponse, PortfolioHolding } from "./types";

export default function App() {
  const [holdings, setHoldings] = useState<PortfolioHolding[]>([]);
  const [useMockData, setUseMockData] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);

  useEffect(() => {
    fetchSamplePortfolio()
      .then(setHoldings)
      .catch((err: Error) => setError(err.message));
  }, []);

  const runAnalysis = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await analyzePortfolio({
        portfolio: holdings,
        use_mock_data: useMockData,
        lookback_days: 252,
      });
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  };

  const handleApproval = async (approved: boolean) => {
    if (!result) return;
    setLoading(true);
    setError(null);
    try {
      const response = await approveSession(result.session_id, approved);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="mx-auto min-h-screen max-w-6xl px-4 py-8">
      <header className="mb-8">
        <p className="text-sm uppercase tracking-[0.2em] text-emerald-400">IITM Capstone</p>
        <h1 className="mt-2 text-3xl font-bold">Portfolio Risk & Compliance Monitor</h1>
        <p className="mt-2 max-w-3xl text-slate-400">
          Five specialized agents orchestrated with LangGraph to ingest data, compute risk, score news sentiment,
          enforce compliance, and generate reports.
        </p>
      </header>

      {error && <p className="mb-4 rounded-lg bg-rose-500/10 px-4 py-3 text-sm text-rose-300">{error}</p>}

      <div className="space-y-6">
        <Dashboard
          holdings={holdings}
          useMockData={useMockData}
          loading={loading}
          onToggleMock={setUseMockData}
          onAnalyze={runAnalysis}
        />
        <RiskCharts result={result} />
        <TraceViewer traces={result?.agent_traces ?? []} />
        <ReportPanel result={result} onApprove={handleApproval} />
      </div>
    </main>
  );
}
