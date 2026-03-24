import type {
  Financial, Disclosure, Contract, PipelineSummary,
  SimulationRequest, SimulationResult,
  ValuationRequest, ValuationResult,
  StaticGuardrail, DynamicGuardrailResponse,
  BenchmarkItem, TrackedEvent,
} from '../types';

const BASE = '/api';

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
  return res.json();
}

// Financials
export const getFinancials = (period?: string) =>
  fetchJSON<Financial[]>(`/financials${period ? `?period=${period}` : ''}`);

// DART Disclosures
export const syncDart = () => fetchJSON<{ status: string }>('/dart/sync');

export const getDisclosures = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : '';
  return fetchJSON<Disclosure[]>(`/dart/disclosures${qs}`);
};

// Contracts
export const getContracts = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : '';
  return fetchJSON<Contract[]>(`/contracts${qs}`);
};

export const getPipeline = () => fetchJSON<PipelineSummary>('/pipeline');

// Simulation
export const simulate = (req: SimulationRequest) =>
  fetchJSON<SimulationResult>('/simulate', {
    method: 'POST',
    body: JSON.stringify(req),
  });

// Valuation
export const valuate = (req: ValuationRequest) =>
  fetchJSON<ValuationResult>('/valuate', {
    method: 'POST',
    body: JSON.stringify(req),
  });

// Guardrail
export const getStaticGuardrail = (variable: string) =>
  fetchJSON<StaticGuardrail>(`/guardrail/static?variable=${variable}`);

export const askGuardrail = (variable: string, question: string) =>
  fetchJSON<DynamicGuardrailResponse>('/guardrail/ask', {
    method: 'POST',
    body: JSON.stringify({ variable, question }),
  });

// Benchmark
export const getAirsBenchmark = () =>
  fetchJSON<BenchmarkItem[]>('/benchmark/airs');

// Events
export const getEvents = () => fetchJSON<TrackedEvent[]>('/events');
