import type { AnalyzeResponse } from "../types";

interface Props {
  result: AnalyzeResponse | null;
  onApprove: (approved: boolean) => void;
}

export function ReportPanel({ result, onApprove }: Props) {
  if (!result) return null;

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold">Risk Report</h3>
          <p className="text-sm text-slate-400">Session: {result.session_id}</p>
        </div>
        <span className="rounded-full bg-slate-800 px-3 py-1 text-xs uppercase tracking-wide text-slate-300">
          {result.status}
        </span>
      </div>

      {result.human_approval_required && (
        <div className="mb-4 rounded-lg border border-amber-500/40 bg-amber-500/10 p-4">
          <p className="text-sm text-amber-200">Compliance breach detected. Approve to generate the final report.</p>
          <div className="mt-3 flex gap-3">
            <button
              onClick={() => onApprove(true)}
              className="rounded-lg bg-emerald-500 px-3 py-1.5 text-sm font-medium text-slate-950"
            >
              Approve
            </button>
            <button
              onClick={() => onApprove(false)}
              className="rounded-lg bg-rose-500 px-3 py-1.5 text-sm font-medium text-white"
            >
              Reject
            </button>
          </div>
        </div>
      )}

      {result.compliance_flags.length > 0 && (
        <ul className="mb-4 space-y-2 text-sm">
          {result.compliance_flags.map((flag, index) => (
            <li key={`${flag.rule_id}-${index}`} className="rounded-md bg-slate-950/70 px-3 py-2">
              <span className="font-medium uppercase text-rose-300">{flag.severity}</span>: {flag.message}
            </li>
          ))}
        </ul>
      )}

      {result.final_report ? (
        <pre className="max-h-96 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-950/80 p-4 text-sm text-slate-200">
          {result.final_report}
        </pre>
      ) : (
        <p className="text-sm text-slate-400">Final report will appear after compliance approval.</p>
      )}
    </section>
  );
}
