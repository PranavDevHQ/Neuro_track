const RAW_API_BASE = import.meta.env.VITE_API_URL || "/api";
export const API_BASE = RAW_API_BASE.replace(/\/$/, "");

export interface UserInfo {
  email: string;
  full_name: string;
  role: string;
}

export interface BusinessSummary {
  business_id: string;
  sector: string;
  requested_capital: number;
  risk_score: number;
  expected_recovery_prob: number;
  expected_value: number;
  distress: number;
  status: "critical" | "watch" | "stable";
}

export interface DriverItem {
  feature: string;
  label: string;
  value: number;
  feature_value: number;
}

export interface ExplainResponse {
  business_id: string;
  sector: string;
  requested_capital: number;
  risk_score: number;
  expected_recovery_prob: number;
  status: "critical" | "watch" | "stable";
  features: Record<string, number>;
  drivers: DriverItem[];
}

export interface WhatIfResponse {
  business_id: string;
  risk_score: number;
  expected_recovery_prob: number;
  status: "critical" | "watch" | "stable";
  drivers: DriverItem[];
}

export interface FundedBusiness {
  business_id: string;
  sector: string;
  risk_score: number;
  requested_capital: number;
  expected_recovery_prob: number;
  expected_value: number;
}

export interface StrategyResult {
  n_funded: number;
  capital_deployed: number;
  expected_value: number;
  efficiency_pct: number;
  businesses: FundedBusiness[];
}

export interface AllocationDiffItem {
  business_id: string;
  sector: string;
  risk_score: number;
  requested_capital: number;
  expected_recovery_prob: number;
  expected_value: number;
  reason: string;
}

export interface AllocateResponse {
  allocation_id: number;
  budget_lakhs: number;
  n_candidates: number;
  uplift_pct: number;
  baseline: StrategyResult;
  optimizer: StrategyResult;
  skipped_by_optimizer: AllocationDiffItem[];
  picked_by_optimizer: AllocationDiffItem[];
}

export interface DecisionRecord {
  id: number;
  allocation_id: number;
  recommended_action: string;
  decision: string;
  reason: string;
  decided_by: string;
  created_at: string;
  budget_lakhs: number | null;
  baseline_expected_value: number | null;
  optimizer_expected_value: number | null;
  optimizer_n_funded: number | null;
}

export interface DecisionSummary {
  total_decisions: number;
  override_count: number;
  override_rate_pct: number;
  top_override_reasons: Array<{ reason: string; count: number }>;
}

const TOKEN_KEY = "neurotrack_token";
const USER_KEY = "neurotrack_user";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setAuth(token: string, user: UserInfo): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearAuth(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getStoredUser(): UserInfo | null {
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as UserInfo;
  } catch {
    return null;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  } catch (err) {
    const detail = err instanceof Error ? err.message : "Network error";
    throw new Error(
      `Cannot reach backend API (${API_BASE}${path}): ${detail}. Ensure uvicorn is running on port 8000.`
    );
  }
  if (res.status === 401 && path !== "/auth/login") {
    clearAuth();
    window.location.href = "/login";
    throw new Error("Session expired");
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) {
        message = typeof errBody.detail === "string" ? errBody.detail : JSON.stringify(errBody.detail);
      }
    } catch {
      // ignore non-json errors
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export async function login(email: string, password: string): Promise<{ access_token: string; user: UserInfo }> {
  return request<{ access_token: string; user: UserInfo }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function fetchBusinesses(params?: {
  sector?: string;
  status?: string;
  search?: string;
  limit?: number;
}): Promise<BusinessSummary[]> {
  const sp = new URLSearchParams();
  if (params?.sector && params.sector !== "all") sp.set("sector", params.sector);
  if (params?.status && params.status !== "all") sp.set("status", params.status);
  if (params?.search) sp.set("search", params.search);
  sp.set("limit", String(params?.limit ?? 1000));
  return request<BusinessSummary[]>(`/businesses?${sp.toString()}`);
}

export async function fetchBusinessExplain(businessId: string): Promise<ExplainResponse> {
  return request<ExplainResponse>(`/businesses/${encodeURIComponent(businessId)}/explain`);
}

export async function runWhatIf(
  businessId: string,
  features: Record<string, number>
): Promise<WhatIfResponse> {
  return request<WhatIfResponse>("/whatif", {
    method: "POST",
    body: JSON.stringify({ business_id: businessId, features }),
  });
}

export interface CounterfactualResponse {
  business_id: string;
  budget_lakhs: number;
  currently_funded: boolean;
  is_candidate: boolean;
  budget_counterfactual: string;
  feature_counterfactual: string;
  n_funded: number;
  optimizer_expected_value: number;
  funded_sample: string[];
}

export async function fetchCounterfactual(
  businessId: string,
  budget = 150,
  falseRescueCost = 1.0,
  missedRescueCost = 1.0
): Promise<CounterfactualResponse> {
  return request<CounterfactualResponse>(`/businesses/${encodeURIComponent(businessId)}/counterfactual`, {
    method: "POST",
    body: JSON.stringify({
      budget,
      false_rescue_cost: falseRescueCost,
      missed_rescue_cost: missedRescueCost,
    }),
  });
}

export async function runAllocation(budget: number): Promise<AllocateResponse> {
  return request<AllocateResponse>("/allocate", {
    method: "POST",
    body: JSON.stringify({ budget }),
  });
}

export async function submitDecision(
  allocationId: number,
  decision: string,
  reason: string,
  recommendedAction = "Approve Optimizer"
): Promise<DecisionRecord> {
  return request<DecisionRecord>("/decisions", {
    method: "POST",
    body: JSON.stringify({
      allocation_id: allocationId,
      recommended_action: recommendedAction,
      decision,
      reason,
    }),
  });
}

export async function fetchDecisionSummary(): Promise<DecisionSummary> {
  return request<DecisionSummary>("/decisions/summary");
}

export interface SentinelDriverMove {
  feature: string;
  label: string;
  delta_shap: number;
  current_shap: number;
}

export interface SentinelItem {
  business_id: string;
  sector: string;
  risk_score: number;
  prev_risk_score: number;
  risk_delta: number;
  status: "critical" | "watch" | "stable";
  top_moved_drivers: SentinelDriverMove[];
}

export interface SentinelResponse {
  quarter: string;
  quarters: string[];
  alerts: SentinelItem[];
  items: SentinelItem[];
}

export async function fetchSentinel(quarter: string): Promise<SentinelResponse> {
  return request<SentinelResponse>(`/sentinel?quarter=${encodeURIComponent(quarter)}`);
}

export async function fetchDecisions(): Promise<DecisionRecord[]> {
  return request<DecisionRecord[]>("/decisions");
}
