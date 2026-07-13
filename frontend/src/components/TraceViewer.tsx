import type { AgentTrace } from "../types";

interface Props {
  traces: AgentTrace[];
}

export function TraceViewer({ traces }: Props) {
  if (!traces.length) {
    return (
      <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
        <h3 className="text-lg font-semibold">Agent Trace Viewer</h3>
        <p className="mt-2 text-sm text-slate-400">Run an analysis to see step-by-step agent activity.</p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
      <h3 className="mb-4 text-lg font-semibold">Agent Trace Viewer</h3>
      <ol className="space-y-3">
        {traces.map((trace, index) => (
          <li key={`${trace.agent_name}-${index}`} className="rounded-lg border border-slate-800 bg-slate-950/60 p-4">
            <div className="flex items-center justify-between gap-3">
              <span className="font-medium">{trace.agent_name}</span>
              <span
                className={`rounded-full px-2 py-0.5 text-xs ${
                  trace.status === "success" ? "bg-emerald-500/20 text-emerald-300" : "bg-rose-500/20 text-rose-300"
                }`}
              >
                {trace.status}
              </span>
            </div>
            <p className="mt-2 text-sm text-slate-300">{trace.summary}</p>
            {trace.metadata?.latency_ms != null && (
              <p className="mt-1 text-xs text-slate-500">{String(trace.metadata.latency_ms)} ms</p>
            )}
          </li>
        ))}
      </ol>
    </section>
  );
}
