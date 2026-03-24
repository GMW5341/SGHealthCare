"""SOTP + DCF valuation router."""

from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()


# ── Sub-schemas (shared with simulation) ──────────────────────────────────────

class SimulationResultInput(BaseModel):
    """Simulation output fed into valuation."""
    hw_revenue: float
    sw_revenue: float
    center_revenue: float
    total_revenue: float
    cogs: float
    sga: float
    op_income: float
    net_income: float
    eps: float
    ebitda: float


class MultiplesInput(BaseModel):
    hw_ev_ebitda: float = Field(12.0, description="HW segment EV/EBITDA multiple")
    sw_ps: float = Field(15.0, description="SW segment Price/Sales multiple")
    center_ev_ebitda: float = Field(10.0, description="Center segment EV/EBITDA multiple")


class DCFParams(BaseModel):
    wacc: float = Field(0.10, description="Weighted-average cost of capital")
    perpetual_growth: float = Field(0.02, description="Terminal perpetual growth rate")
    projection_years: int = Field(5, description="Number of years to project FCF")


class EventInput(BaseModel):
    name: str = Field(..., description="Event name, e.g. 'FDA 510(k) Approval'")
    success_ev_impact: float = Field(..., description="EV impact if event succeeds (백만원)")
    failure_ev_impact: float = Field(0.0, description="EV impact if event fails (백만원)")
    probability: float = Field(0.5, description="Probability of success (0-1)")


# ── Request ───────────────────────────────────────────────────────────────────

class ValuationRequest(BaseModel):
    simulation: SimulationResultInput
    multiples: MultiplesInput = Field(default_factory=MultiplesInput)
    dcf: DCFParams = Field(default_factory=DCFParams)
    net_cash: float = Field(15000.0, description="Net cash position (백만원)")
    diluted_shares: int = Field(48_000_000, description="Diluted shares outstanding")
    depreciation: float = Field(8000.0, description="Annual depreciation (백만원)")
    capex: float = Field(5000.0, description="Annual capex (백만원)")
    events: list[EventInput] = Field(default_factory=list)


# ── Response ──────────────────────────────────────────────────────────────────

class SOTPResult(BaseModel):
    hw_ev: float
    sw_ev: float
    center_ev: float
    net_cash: float
    total_ev: float
    equity_value: float
    target_price: float


class FCFFProjection(BaseModel):
    year: int
    fcff: float
    discounted: float


class DCFResult(BaseModel):
    fcff_projections: list[FCFFProjection]
    terminal_value: float
    enterprise_value: float
    equity_value: float
    target_price: float


class EventImpact(BaseModel):
    name: str
    probability: float
    expected_ev_impact: float


class ScenarioComparison(BaseModel):
    label: str
    total_ev: float
    target_price: float


class ValuationResponse(BaseModel):
    sotp: SOTPResult
    dcf: DCFResult
    probability_weighted_ev: float
    event_impacts: list[EventImpact]
    scenarios: list[ScenarioComparison]


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.post("/valuate", response_model=ValuationResponse)
async def run_valuation(req: ValuationRequest):
    """Compute SOTP and DCF valuations from simulation results.

    Also folds in probability-weighted event impacts.
    """
    sim = req.simulation

    # ── SOTP ──────────────────────────────────────────────────────────────
    # Approximate segment EBITDA splits proportional to revenue
    total_rev = sim.total_revenue or 1.0
    hw_share = sim.hw_revenue / total_rev
    sw_share = sim.sw_revenue / total_rev
    center_share = sim.center_revenue / total_rev

    total_ebitda = sim.ebitda if sim.ebitda else (sim.op_income + req.depreciation)

    hw_ebitda = total_ebitda * hw_share
    center_ebitda = total_ebitda * center_share

    hw_ev = hw_ebitda * req.multiples.hw_ev_ebitda
    sw_ev = sim.sw_revenue * req.multiples.sw_ps
    center_ev = center_ebitda * req.multiples.center_ev_ebitda

    sotp_total_ev = hw_ev + sw_ev + center_ev
    sotp_equity = sotp_total_ev + req.net_cash
    sotp_target = sotp_equity / req.diluted_shares * 1_000_000 if req.diluted_shares else 0

    sotp = SOTPResult(
        hw_ev=round(hw_ev, 1),
        sw_ev=round(sw_ev, 1),
        center_ev=round(center_ev, 1),
        net_cash=round(req.net_cash, 1),
        total_ev=round(sotp_total_ev, 1),
        equity_value=round(sotp_equity, 1),
        target_price=round(sotp_target, 0),
    )

    # ── DCF ───────────────────────────────────────────────────────────────
    base_fcff = sim.op_income * (1 - 0.22) + req.depreciation - req.capex
    projections: list[FCFFProjection] = []
    growth = 0.08  # assume 8% FCFF growth for projection
    cumulative_pv = 0.0
    for yr in range(1, req.dcf.projection_years + 1):
        fcff = base_fcff * ((1 + growth) ** yr)
        disc = fcff / ((1 + req.dcf.wacc) ** yr)
        cumulative_pv += disc
        projections.append(
            FCFFProjection(year=yr, fcff=round(fcff, 1), discounted=round(disc, 1))
        )

    last_fcff = projections[-1].fcff if projections else base_fcff
    terminal = last_fcff * (1 + req.dcf.perpetual_growth) / (req.dcf.wacc - req.dcf.perpetual_growth)
    terminal_pv = terminal / ((1 + req.dcf.wacc) ** req.dcf.projection_years)

    dcf_ev = cumulative_pv + terminal_pv
    dcf_equity = dcf_ev + req.net_cash
    dcf_target = dcf_equity / req.diluted_shares * 1_000_000 if req.diluted_shares else 0

    dcf = DCFResult(
        fcff_projections=projections,
        terminal_value=round(terminal_pv, 1),
        enterprise_value=round(dcf_ev, 1),
        equity_value=round(dcf_equity, 1),
        target_price=round(dcf_target, 0),
    )

    # ── Events probability weighting ─────────────────────────────────────
    event_impacts: list[EventImpact] = []
    total_event_ev = 0.0
    for e in req.events:
        expected = e.probability * e.success_ev_impact + (1 - e.probability) * e.failure_ev_impact
        total_event_ev += expected
        event_impacts.append(
            EventImpact(name=e.name, probability=e.probability, expected_ev_impact=round(expected, 1))
        )

    blended_ev = (sotp_total_ev + dcf_ev) / 2 + total_event_ev

    # ── Scenario table ────────────────────────────────────────────────────
    def _tp(ev: float) -> float:
        eq = ev + req.net_cash
        return round(eq / req.diluted_shares * 1_000_000, 0) if req.diluted_shares else 0

    scenarios = [
        ScenarioComparison(label="SOTP", total_ev=round(sotp_total_ev, 1), target_price=sotp_target),
        ScenarioComparison(label="DCF", total_ev=round(dcf_ev, 1), target_price=dcf_target),
        ScenarioComparison(label="Blended (prob-weighted)", total_ev=round(blended_ev, 1), target_price=_tp(blended_ev)),
    ]

    return ValuationResponse(
        sotp=sotp,
        dcf=dcf,
        probability_weighted_ev=round(blended_ev, 1),
        event_impacts=event_impacts,
        scenarios=scenarios,
    )
