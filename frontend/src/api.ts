import type { AnalyzeRequest, AnalyzeResponse, PortfolioHolding } from "./types";

const API_PREFIX = "/api/v1";

export async function fetchSamplePortfolio(): Promise<PortfolioHolding[]> {
  const response = await fetch(`${API_PREFIX}/portfolio/sample`);
  if (!response.ok) throw new Error("Failed to load sample portfolio");
  return response.json();
}

export async function analyzePortfolio(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_PREFIX}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error("Analysis failed");
  return response.json();
}

export async function approveSession(sessionId: string, approved: boolean): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_PREFIX}/approve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, approved }),
  });
  if (!response.ok) throw new Error("Approval action failed");
  return response.json();
}

export async function fetchReport(sessionId: string): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_PREFIX}/report/${sessionId}`);
  if (!response.ok) throw new Error("Report not found");
  return response.json();
}
