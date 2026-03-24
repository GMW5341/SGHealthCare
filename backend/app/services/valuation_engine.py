"""SOTP + DCF + event-based probability-weighted valuation engine.

All monetary values in 백만원 (millions of KRW).
Shares in 백만주 (millions of shares).
Target price output in KRW (원).
"""

from __future__ import annotations

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Input / Output schemas
# ---------------------------------------------------------------------------

# --- SOTP ---


class SOTPInput(BaseModel):
    hw_ebitda: float = Field(..., description="HW EBITDA (백만원)")
    sw_revenue: float = Field(..., description="SW Revenue (백만원)")
    center_ebitda: float = Field(..., description="Center EBITDA (백만원)")
    hw_ev_ebitda_multiple: float = Field(..., description="HW EV/EBITDA 배수")
    sw_ps_multiple: float = Field(..., description="SW P/S 배수")
    center_ev_ebitda_multiple: float = Field(..., description="Center EV/EBITDA 배수")
    net_cash: float = Field(0.0, description="순현금 (백만원)")
    diluted_shares: float = Field(..., gt=0, description="희석 주식수 (백만주)")


class SOTPOutput(BaseModel):
    hw_ev: float
    sw_ev: float
    center_ev: float
    total_ev: float
    equity_value: float
    target_price: float  # 원


# --- DCF ---


class DCFInput(BaseModel):
    ebit: float = Field(..., description="EBIT (백만원)")
    tax_rate: float = Field(0.22, ge=0, le=1)
    depreciation: float = Field(0.0, ge=0, description="감가상각비 (백만원)")
    capex: float = Field(0.0, ge=0, description="CAPEX (백만원)")
    working_capital_change: float = Field(0.0, description="운전자본 변동 (백만원)")
    projection_years: int = Field(5, ge=1, le=20)
    revenue_growth_rate: float = Field(0.1, description="연간 FCFF 성장률")
    wacc: float = Field(0.10, gt=0, le=1, description="가중평균자본비용")
    perpetual_growth: float = Field(0.02, ge=0, description="영구 성장률")
    net_cash: float = Field(0.0, description="순현금 (백만원)")
    diluted_shares: float = Field(..., gt=0, description="희석 주식수 (백만주)")


class DCFOutput(BaseModel):
    initial_fcff: float
    projected_fcffs: list[float]
    terminal_value: float
    pv_fcffs: float
    pv_terminal: float
    enterprise_value: float
    equity_value: float
    target_price: float  # 원


# --- Event-based probability weighting ---


class EventScenario(BaseModel):
    name: str = Field(..., description="이벤트 명 (e.g. 'FDA 승인')")
    success_ev_impact_pct: float = Field(
        ..., description="성공 시 EV 변동률 (0.15 = +15 %)"
    )
    failure_ev_impact_pct: float = Field(
        ..., description="실패 시 EV 변동률 (-0.10 = -10 %)"
    )
    probability: float = Field(..., ge=0, le=1, description="성공 확률")


class EventWeightingInput(BaseModel):
    base_ev: float = Field(..., description="기본 EV (백만원)")
    events: list[EventScenario]
    net_cash: float = Field(0.0)
    diluted_shares: float = Field(..., gt=0, description="희석 주식수 (백만주)")


class EventDetail(BaseModel):
    name: str
    probability: float
    expected_impact_pct: float


class EventWeightingOutput(BaseModel):
    base_ev: float
    total_adjustment_pct: float
    adjusted_ev: float
    equity_value: float
    target_price: float  # 원
    event_details: list[EventDetail]


# ---------------------------------------------------------------------------
# Valuation functions
# ---------------------------------------------------------------------------


def calculate_sotp(inp: SOTPInput) -> SOTPOutput:
    """Sum-of-the-Parts valuation."""

    hw_ev = round(inp.hw_ebitda * inp.hw_ev_ebitda_multiple, 2)
    sw_ev = round(inp.sw_revenue * inp.sw_ps_multiple, 2)
    center_ev = round(inp.center_ebitda * inp.center_ev_ebitda_multiple, 2)
    total_ev = round(hw_ev + sw_ev + center_ev, 2)
    equity_value = round(total_ev + inp.net_cash, 2)
    # 백만원 ÷ 백만주 = 원
    target_price = round(equity_value / inp.diluted_shares, 0)

    return SOTPOutput(
        hw_ev=hw_ev,
        sw_ev=sw_ev,
        center_ev=center_ev,
        total_ev=total_ev,
        equity_value=equity_value,
        target_price=target_price,
    )


def calculate_dcf(inp: DCFInput) -> DCFOutput:
    """FCFF-based DCF valuation with terminal value."""

    # Year 0 FCFF
    initial_fcff = round(
        inp.ebit * (1 - inp.tax_rate)
        + inp.depreciation
        - inp.capex
        - inp.working_capital_change,
        2,
    )

    projected: list[float] = []
    pv_sum = 0.0
    fcff = initial_fcff

    for year in range(1, inp.projection_years + 1):
        fcff = round(fcff * (1 + inp.revenue_growth_rate), 2)
        projected.append(fcff)
        pv_sum += fcff / ((1 + inp.wacc) ** year)

    pv_fcffs = round(pv_sum, 2)

    # Terminal value (Gordon Growth)
    fcff_n1 = fcff * (1 + inp.perpetual_growth)
    if inp.wacc <= inp.perpetual_growth:
        terminal_value = 0.0  # safety: avoid division by zero / negative
    else:
        terminal_value = round(fcff_n1 / (inp.wacc - inp.perpetual_growth), 2)

    pv_terminal = round(
        terminal_value / ((1 + inp.wacc) ** inp.projection_years), 2
    )

    enterprise_value = round(pv_fcffs + pv_terminal, 2)
    equity_value = round(enterprise_value + inp.net_cash, 2)
    target_price = round(equity_value / inp.diluted_shares, 0)

    return DCFOutput(
        initial_fcff=initial_fcff,
        projected_fcffs=projected,
        terminal_value=terminal_value,
        pv_fcffs=pv_fcffs,
        pv_terminal=pv_terminal,
        enterprise_value=enterprise_value,
        equity_value=equity_value,
        target_price=target_price,
    )


def apply_event_weighting(inp: EventWeightingInput) -> EventWeightingOutput:
    """Apply event-based probability weighting to a base EV."""

    details: list[EventDetail] = []
    total_adj = 0.0

    for ev in inp.events:
        expected = (
            ev.probability * ev.success_ev_impact_pct
            + (1 - ev.probability) * ev.failure_ev_impact_pct
        )
        total_adj += expected
        details.append(
            EventDetail(
                name=ev.name,
                probability=ev.probability,
                expected_impact_pct=round(expected, 4),
            )
        )

    adjusted_ev = round(inp.base_ev * (1 + total_adj), 2)
    equity_value = round(adjusted_ev + inp.net_cash, 2)
    target_price = round(equity_value / inp.diluted_shares, 0)

    return EventWeightingOutput(
        base_ev=inp.base_ev,
        total_adjustment_pct=round(total_adj, 4),
        adjusted_ev=adjusted_ev,
        equity_value=equity_value,
        target_price=target_price,
        event_details=details,
    )
