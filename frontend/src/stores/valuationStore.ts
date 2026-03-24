import { create } from 'zustand';
import type { ValuationResult, Multiples, DCFParams, EventInput } from '../types';

interface ValuationStore {
  multiples: Multiples;
  dcfParams: DCFParams;
  events: EventInput[];
  results: Record<string, ValuationResult>;
  loading: boolean;

  setMultiples: (m: Partial<Multiples>) => void;
  setDCFParams: (d: Partial<DCFParams>) => void;
  setEvents: (e: EventInput[]) => void;
  setResult: (scenario: string, r: ValuationResult) => void;
  setLoading: (l: boolean) => void;
}

export const useValuationStore = create<ValuationStore>((set) => ({
  multiples: {
    hw_ev_ebitda: 12,
    sw_ps: 20,
    center_ev_ebitda: 15,
  },
  dcfParams: {
    wacc: 0.11,
    perpetual_growth: 0.025,
    projection_years: 5,
    capex: 1500,
    working_capital_change: 200,
  },
  events: [
    { name: 'FDA 510(k) 승인', success_ev_impact_pct: 15, failure_ev_impact_pct: -5, probability: 0.70 },
    { name: '서울메디컬센터 2호점', success_ev_impact_pct: 8, failure_ev_impact_pct: 0, probability: 0.60 },
    { name: '대형 수주 (50억+)', success_ev_impact_pct: 5, failure_ev_impact_pct: 0, probability: 0.50 },
    { name: '유상증자/CB 발행', success_ev_impact_pct: 0, failure_ev_impact_pct: -15, probability: 0.30 },
  ],
  results: {},
  loading: false,

  setMultiples: (m) => set((s) => ({ multiples: { ...s.multiples, ...m } })),
  setDCFParams: (d) => set((s) => ({ dcfParams: { ...s.dcfParams, ...d } })),
  setEvents: (events) => set({ events }),
  setResult: (scenario, result) => set((s) => ({
    results: { ...s.results, [scenario]: result },
  })),
  setLoading: (loading) => set({ loading }),
}));
