import { create } from 'zustand';
import type {
  ScenarioName, HWAssumptions, SWAssumptions,
  CenterAssumptions, FinancialAssumptions,
  SimulationResult, ProductAssumption,
} from '../types';

const DEFAULT_PRODUCTS: ProductAssumption[] = [
  { product_type: 'XRAY', units: 350, asp: 80, growth_rate: 0.05 },
  { product_type: 'CT', units: 30, asp: 400, growth_rate: 0.15 },
  { product_type: 'MRI', units: 20, asp: 450, growth_rate: 0.20 },
  { product_type: 'ULTRASOUND', units: 50, asp: 60, growth_rate: 0.05 },
];

const DEFAULT_HW: HWAssumptions = {
  products: DEFAULT_PRODUCTS,
  capacity_limit: 50000,
  overseas_ratio: 0.78,
};

const DEFAULT_SW: SWAssumptions = {
  current_installations: 30,
  fda_approved: false,
  fda_approval_probability: 0.70,
  post_fda_annual_new: 35,
  annual_license_fee: 30,
  hw_bundle_ratio: 0.70,
  big3_tam_erosion: 0.50,
};

const DEFAULT_CENTER: CenterAssumptions = {
  centers: [
    { name: '알마티 1호점', opened_date: '2025-09-01', monthly_cases: 300, rev_per_case: 0.15 },
  ],
  ramp_months: 12,
  equipment_supply_rev_per_center: 2000,
};

const DEFAULT_FINANCIAL: FinancialAssumptions = {
  cogs_ratio: 0.62,
  sga_ratio: 0.28,
  tax_rate: 0.22,
  diluted_shares: 20.5,
  net_cash: 5000,
  depreciation: 800,
};

interface SimulationStore {
  scenario: ScenarioName;
  hw: HWAssumptions;
  sw: SWAssumptions;
  center: CenterAssumptions;
  financial: FinancialAssumptions;
  result: SimulationResult | null;
  loading: boolean;

  setScenario: (s: ScenarioName) => void;
  updateHW: (patch: Partial<HWAssumptions>) => void;
  updateSW: (patch: Partial<SWAssumptions>) => void;
  updateCenter: (patch: Partial<CenterAssumptions>) => void;
  updateFinancial: (patch: Partial<FinancialAssumptions>) => void;
  setResult: (r: SimulationResult | null) => void;
  setLoading: (l: boolean) => void;
  loadScenarioPreset: (s: ScenarioName) => void;
}

export const useSimulationStore = create<SimulationStore>((set) => ({
  scenario: 'base',
  hw: DEFAULT_HW,
  sw: DEFAULT_SW,
  center: DEFAULT_CENTER,
  financial: DEFAULT_FINANCIAL,
  result: null,
  loading: false,

  setScenario: (scenario) => set({ scenario }),
  updateHW: (patch) => set((s) => ({ hw: { ...s.hw, ...patch } })),
  updateSW: (patch) => set((s) => ({ sw: { ...s.sw, ...patch } })),
  updateCenter: (patch) => set((s) => ({ center: { ...s.center, ...patch } })),
  updateFinancial: (patch) => set((s) => ({ financial: { ...s.financial, ...patch } })),
  setResult: (result) => set({ result }),
  setLoading: (loading) => set({ loading }),
  loadScenarioPreset: (scenario) => {
    const multiplier = scenario === 'bull' ? 1.2 : scenario === 'bear' ? 0.8 : 1.0;
    set({
      scenario,
      hw: {
        ...DEFAULT_HW,
        products: DEFAULT_PRODUCTS.map(p => ({
          ...p,
          units: Math.round(p.units * multiplier),
          growth_rate: p.growth_rate * multiplier,
        })),
      },
      sw: {
        ...DEFAULT_SW,
        fda_approval_probability: scenario === 'bull' ? 0.85 : scenario === 'bear' ? 0.50 : 0.70,
        post_fda_annual_new: Math.round(35 * multiplier),
      },
      center: {
        ...DEFAULT_CENTER,
        centers: scenario === 'bull'
          ? [
              ...DEFAULT_CENTER.centers,
              { name: '2호점', opened_date: '2026-06-01', monthly_cases: 400, rev_per_case: 0.15 },
            ]
          : DEFAULT_CENTER.centers,
      },
    });
  },
}));
