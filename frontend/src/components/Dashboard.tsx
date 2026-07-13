import type { PortfolioHolding } from "../types";

interface Props {
  holdings: PortfolioHolding[];
  useMockData: boolean;
  loading: boolean;
  onToggleMock: (value: boolean) => void;
  onAnalyze: () => void;
}

export function Dashboard({
  holdings,
  useMockData,
  loading,
  onToggleMock,
  onAnalyze,
}: Props) {
  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold">Portfolio Input</h2>
          <p className="text-sm text-slate-400">Submit holdings to run the multi-agent pipeline.</p>
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-300">
          <input
            type="checkbox"
            checked={useMockData}
            onChange={(e) => onToggleMock(e.target.checked)}
            className="rounded border-slate-600 bg-slate-800"
          />
          Use mock market data
        </label>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full text-left text-sm">
          <thead className="text-slate-400">
            <tr>
              <th className="pb-2 pr-4">Ticker</th>
              <th className="pb-2 pr-4">Quantity</th>
              <th className="pb-2 pr-4">Sector</th>
            </tr>
          </thead>
          <tbody>
            {holdings.map((holding) => (
              <tr key={holding.ticker} className="border-t border-slate-800">
                <td className="py-2 pr-4 font-medium">{holding.ticker}</td>
                <td className="py-2 pr-4">{holding.quantity}</td>
                <td className="py-2 pr-4">{holding.sector}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <button
        onClick={onAnalyze}
        disabled={loading}
        className="mt-5 rounded-lg bg-emerald-500 px-4 py-2 font-medium text-slate-950 hover:bg-emerald-400 disabled:opacity-60"
      >
        {loading ? "Running agents..." : "Run Analysis"}
      </button>
    </section>
  );
}
