import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { AnalyzeResponse } from "../types";

interface Props {
  result: AnalyzeResponse | null;
}

export function RiskCharts({ result }: Props) {
  if (!result) return null;

  const varData = Object.entries(result.risk_metrics).map(([ticker, metrics]) => ({
    ticker,
    var: Math.abs(metrics.var_95 * 100),
    volatility: metrics.volatility * 100,
  }));

  const sentimentData = Object.entries(result.sentiment_scores).map(([ticker, score]) => ({
    ticker,
    score,
  }));

  return (
    <section className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
        <h3 className="mb-4 text-lg font-semibold">VaR & Volatility</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={varData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="ticker" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip />
              <Bar dataKey="var" fill="#f97316" name="VaR %" />
              <Bar dataKey="volatility" fill="#38bdf8" name="Volatility %" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
        <h3 className="mb-4 text-lg font-semibold">News Sentiment</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={sentimentData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="ticker" stroke="#94a3b8" />
              <YAxis domain={[-1, 1]} stroke="#94a3b8" />
              <Tooltip />
              <Bar dataKey="score" fill="#a78bfa" name="Sentiment" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </section>
  );
}
