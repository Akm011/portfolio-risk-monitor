export interface PortfolioHolding {
  ticker: string;
  quantity: number;
  sector: string;
  avg_cost?: number;
}

export interface RiskMetrics {
  ticker: string;
  var_95: number;
  sharpe_ratio: number;
  max_drawdown: number;
  volatility: number;
  current_price: number;
  position_value: number;
}

export interface ComplianceFlag {
  rule_id: string;
  ticker?: string;
  message: string;
  severity: "info" | "warning" | "breach";
  threshold?: number;
  actual_value?: number;
}

export interface AgentTrace {
  agent_name: string;
  started_at: string;
  ended_at: string;
  status: string;
  summary: string;
  metadata?: Record<string, unknown>;
}

export interface AnalyzeResponse {
  session_id: string;
  status: string;
  human_approval_required: boolean;
  compliance_flags: ComplianceFlag[];
  risk_metrics: Record<string, RiskMetrics>;
  sentiment_scores: Record<string, number>;
  final_report?: string | null;
  agent_traces: AgentTrace[];
}

export interface AnalyzeRequest {
  portfolio: PortfolioHolding[];
  use_mock_data?: boolean;
  lookback_days?: number;
}
