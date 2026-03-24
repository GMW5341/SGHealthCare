// ===== Enums =====
export type ProductType = 'MRI' | 'CT' | 'XRAY' | 'AI_SW' | 'ULTRASOUND' | 'DENTAL' | 'UNKNOWN';
export type RegionType = 'CENTRAL_ASIA' | 'SOUTH_AMERICA' | 'SOUTHEAST_ASIA' | 'MIDDLE_EAST' | 'NORTH_AMERICA' | 'DOMESTIC' | 'UNKNOWN';
export type EventType = 'FDA' | 'CENTER' | 'DILUTION' | 'PARTNERSHIP' | 'CONTRACT' | 'UNKNOWN';
export type ScenarioName = 'bull' | 'base' | 'bear';

// ===== Financial =====
export interface Financial {
  id: number;
  period: string;
  revenue: number;
  op_income: number;
  net_income: number;
  total_assets: number;
  total_debt: number;
  equity: number;
  depreciation: number;
  capex: number;
  cogs: number;
  sga: number;
  shares_outstanding: number;
}

// ===== Disclosure =====
export interface DomainTag {
  product_type: ProductType;
  region: RegionType;
  event_type: EventType;
  amount: number | null;
  quantity: number | null;
  counterparty: string | null;
  confidence: number;
}

export interface Disclosure {
  id: number;
  rcept_no: string;
  disclosure_type: string;
  title: string;
  filed_at: string;
  domain_tags: DomainTag[];
}

// ===== Contract =====
export interface Contract {
  id: number;
  counterparty: string;
  product_type: ProductType;
  amount: number;
  region: RegionType;
  delivery_date: string;
  quantity: number;
}

// ===== Simulation =====
export interface ProductAssumption {
  product_type: ProductType;
  units: number;
  asp: number;
  growth_rate: number;
}

export interface HWAssumptions {
  products: ProductAssumption[];
  capacity_limit: number;
  overseas_ratio: number;
}

export interface SWAssumptions {
  current_installations: number;
  fda_approved: boolean;
  fda_approval_probability: number;
  post_fda_annual_new: number;
  annual_license_fee: number;
  hw_bundle_ratio: number;
  big3_tam_erosion: number;
}

export interface CenterInput {
  name: string;
  opened_date: string;
  monthly_cases: number;
  rev_per_case: number;
}

export interface CenterAssumptions {
  centers: CenterInput[];
  ramp_months: number;
  equipment_supply_rev_per_center: number;
}

export interface FinancialAssumptions {
  cogs_ratio: number;
  sga_ratio: number;
  tax_rate: number;
  diluted_shares: number;
  net_cash: number;
  depreciation: number;
}

export interface SimulationRequest {
  scenario: ScenarioName;
  hw: HWAssumptions;
  sw: SWAssumptions;
  center: CenterAssumptions;
  financial: FinancialAssumptions;
}

export interface SimulationResult {
  scenario: ScenarioName;
  hw_revenue: number;
  sw_revenue: number;
  center_revenue: number;
  total_revenue: number;
  cogs: number;
  gross_profit: number;
  sga: number;
  op_income: number;
  ebitda: number;
  net_income: number;
  eps: number;
}

// ===== Valuation =====
export interface Multiples {
  hw_ev_ebitda: number;
  sw_ps: number;
  center_ev_ebitda: number;
}

export interface DCFParams {
  wacc: number;
  perpetual_growth: number;
  projection_years: number;
  capex: number;
  working_capital_change: number;
}

export interface EventInput {
  name: string;
  success_ev_impact_pct: number;
  failure_ev_impact_pct: number;
  probability: number;
}

export interface ValuationRequest {
  simulation: SimulationResult;
  multiples: Multiples;
  dcf_params: DCFParams;
  events: EventInput[];
}

export interface SOTPResult {
  hw_ev: number;
  sw_ev: number;
  center_ev: number;
  net_cash: number;
  total_ev: number;
  equity_value: number;
  target_price: number;
}

export interface DCFResult {
  fcff_projections: number[];
  terminal_value: number;
  enterprise_value: number;
  equity_value: number;
  target_price: number;
}

export interface ValuationResult {
  sotp: SOTPResult;
  dcf: DCFResult;
  probability_weighted_target: number;
  scenario: ScenarioName;
}

// ===== Guardrail =====
export interface StaticGuardrail {
  variable: string;
  label_ko: string;
  description: string;
  recommended_range: { low: number; high: number; unit: string };
  data_sources: string[];
}

export interface Evidence {
  type: 'positive' | 'negative' | 'context';
  source: string;
  content: string;
}

export interface DynamicGuardrailResponse {
  recommended_range: { low: number; high: number; unit: string };
  evidences: Evidence[];
  uncertainty: string;
  next_action: string;
}

// ===== Benchmark =====
export interface BenchmarkItem {
  category: string;
  airs_medical: string;
  sg_healthcare: string;
}

// ===== Events =====
export interface TrackedEvent {
  id: string;
  name: string;
  type: EventType;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  probability: number;
  expected_date: string;
  description: string;
  ev_impact_pct: number;
}

// ===== Pipeline =====
export interface PipelineSummary {
  by_product: Record<ProductType, { count: number; total_amount: number }>;
  by_region: Record<RegionType, { count: number; total_amount: number }>;
  total_contracts: number;
  total_amount: number;
}
