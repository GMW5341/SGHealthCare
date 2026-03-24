"""Monte Carlo simulation for SG Healthcare target price distribution.

Randomizes key simulation variables within their ranges, applies
inter-variable correlations, and produces a distribution of target prices.

All monetary values in 백만원 (millions of KRW).
"""

from __future__ import annotations

import logging
import random
from datetime import date
from typing import Optional

import numpy as np
from pydantic import BaseModel, Field

from app.services.simulation_engine import (
    CenterInput,
    CenterRevenueInput,
    HWProduct,
    HWRevenueInput,
    PLInput,
    SWRevenueInput,
    calculate_pl,
    simulate_center_revenue,
    simulate_hw_revenue,
    simulate_sw_revenue,
)
from app.services.valuation_engine import (
    SOTPInput,
    calculate_sotp,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------


class MonteCarloAssumptions(BaseModel):
    """Base assumptions with ranges for Monte Carlo randomization."""

    # HW assumptions
    mri_units_mean: int = Field(80, description="MRI 연간 판매 대수 평균")
    mri_units_std: int = Field(15, description="MRI 판매 대수 표준편차")
    mri_asp_mean: float = Field(400.0, description="MRI ASP 평균 (백만원)")
    mri_asp_std: float = Field(50.0, description="MRI ASP 표준편차")

    ct_units_mean: int = Field(50, description="CT 연간 판매 대수 평균")
    ct_units_std: int = Field(10, description="CT 판매 대수 표준편차")
    ct_asp_mean: float = Field(300.0, description="CT ASP 평균 (백만원)")
    ct_asp_std: float = Field(40.0, description="CT ASP 표준편차")

    xray_units_mean: int = Field(150, description="X-ray 연간 판매 대수 평균")
    xray_units_std: int = Field(25, description="X-ray 판매 대수 표준편차")
    xray_asp_mean: float = Field(50.0, description="X-ray ASP 평균 (백만원)")
    xray_asp_std: float = Field(10.0, description="X-ray ASP 표준편차")

    hw_growth_rate_mean: float = Field(0.10, description="HW 성장률 평균")
    hw_growth_rate_std: float = Field(0.05, description="HW 성장률 표준편차")
    capacity_limit: float = Field(100_000.0, description="생산능력 상한 (백만원)")
    overseas_ratio_mean: float = Field(0.70, description="해외 비중 평균")
    overseas_ratio_std: float = Field(0.05, description="해외 비중 표준편차")

    # SW assumptions
    current_installations: int = Field(150, description="현재 AI SW 설치 기수")
    fda_probability: float = Field(0.65, description="FDA 승인 확률")
    post_fda_annual_new_mean: int = Field(200, description="FDA 후 연간 신규 평균")
    post_fda_annual_new_std: int = Field(50, description="FDA 후 연간 신규 표준편차")
    annual_license_fee_mean: float = Field(50.0, description="연간 라이선스비 평균 (백만원)")
    annual_license_fee_std: float = Field(10.0, description="연간 라이선스비 표준편차")
    hw_bundle_ratio: float = Field(0.30, description="자사장비 번들 비율")
    big3_tam_erosion_mean: float = Field(0.40, description="Big3 잠식률 평균")
    big3_tam_erosion_std: float = Field(0.10, description="Big3 잠식률 표준편차")

    # Center assumptions
    center_monthly_cases_mean: int = Field(300, description="센터 월 검진 건수 평균")
    center_monthly_cases_std: int = Field(80, description="센터 월 검진 건수 표준편차")
    center_rev_per_case_mean: float = Field(0.15, description="건당 매출 평균 (백만원)")
    center_rev_per_case_std: float = Field(0.03, description="건당 매출 표준편차")
    center_count: int = Field(3, description="센터 수")
    equipment_supply_rev_per_center: float = Field(2000.0, description="센터당 장비공급 매출")

    # P&L assumptions
    cogs_ratio_mean: float = Field(0.65, description="매출원가율 평균")
    cogs_ratio_std: float = Field(0.03, description="매출원가율 표준편차")
    sga_ratio_mean: float = Field(0.15, description="판관비율 평균")
    sga_ratio_std: float = Field(0.02, description="판관비율 표준편차")
    depreciation: float = Field(8000.0, description="감가상각비 (백만원)")
    tax_rate: float = Field(0.22, description="법인세율")
    diluted_shares: float = Field(48.0, description="희석 주식수 (백만주)")

    # Valuation multiples
    hw_ev_ebitda_multiple_mean: float = Field(12.0, description="HW EV/EBITDA 배수 평균")
    hw_ev_ebitda_multiple_std: float = Field(2.0, description="HW EV/EBITDA 배수 표준편차")
    sw_ps_multiple_mean: float = Field(15.0, description="SW P/S 배수 평균")
    sw_ps_multiple_std: float = Field(3.0, description="SW P/S 배수 표준편차")
    center_ev_ebitda_multiple_mean: float = Field(10.0, description="Center EV/EBITDA 배수 평균")
    center_ev_ebitda_multiple_std: float = Field(2.0, description="Center EV/EBITDA 배수 표준편차")
    net_cash: float = Field(15000.0, description="순현금 (백만원)")


class MonteCarloResult(BaseModel):
    """Result of a Monte Carlo simulation run."""

    n_simulations: int
    target_prices: list[float] = Field(
        ..., description="All simulated target prices (원)"
    )
    percentile_10: float = Field(..., description="10th percentile (원)")
    percentile_25: float = Field(..., description="25th percentile (원)")
    percentile_50: float = Field(..., description="Median (원)")
    percentile_75: float = Field(..., description="75th percentile (원)")
    percentile_90: float = Field(..., description="90th percentile (원)")
    mean: float = Field(..., description="Mean target price (원)")
    std_dev: float = Field(..., description="Standard deviation (원)")
    fda_approval_rate: float = Field(
        ..., description="Fraction of sims where FDA was approved"
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(value, hi))


def _random_normal_clamped(
    rng: np.random.Generator,
    mean: float,
    std: float,
    lo: float,
    hi: float,
) -> float:
    return _clamp(float(rng.normal(mean, std)), lo, hi)


# ---------------------------------------------------------------------------
# Single simulation run
# ---------------------------------------------------------------------------


def _run_single(
    assumptions: MonteCarloAssumptions,
    rng: np.random.Generator,
) -> float:
    """Run one simulation iteration and return a target price in 원."""

    # --- Randomize HW ---
    growth = _random_normal_clamped(
        rng, assumptions.hw_growth_rate_mean, assumptions.hw_growth_rate_std, -0.20, 0.50
    )
    mri_units = max(0, int(rng.normal(assumptions.mri_units_mean, assumptions.mri_units_std)))
    mri_asp = _random_normal_clamped(rng, assumptions.mri_asp_mean, assumptions.mri_asp_std, 200, 700)
    ct_units = max(0, int(rng.normal(assumptions.ct_units_mean, assumptions.ct_units_std)))
    ct_asp = _random_normal_clamped(rng, assumptions.ct_asp_mean, assumptions.ct_asp_std, 150, 500)
    xray_units = max(0, int(rng.normal(assumptions.xray_units_mean, assumptions.xray_units_std)))
    xray_asp = _random_normal_clamped(rng, assumptions.xray_asp_mean, assumptions.xray_asp_std, 20, 100)
    overseas_ratio = _random_normal_clamped(
        rng, assumptions.overseas_ratio_mean, assumptions.overseas_ratio_std, 0.3, 0.95
    )

    hw_input = HWRevenueInput(
        products=[
            HWProduct(product_type="MRI", units=mri_units, asp=mri_asp, growth_rate=growth),
            HWProduct(product_type="CT", units=ct_units, asp=ct_asp, growth_rate=growth),
            HWProduct(product_type="XRAY", units=xray_units, asp=xray_asp, growth_rate=growth),
        ],
        capacity_limit=assumptions.capacity_limit,
        overseas_ratio=overseas_ratio,
    )
    hw_result = simulate_hw_revenue(hw_input)

    # --- Randomize SW (with FDA correlation) ---
    fda_approved = rng.random() < assumptions.fda_probability

    post_fda_new = max(
        0,
        int(rng.normal(assumptions.post_fda_annual_new_mean, assumptions.post_fda_annual_new_std)),
    )
    license_fee = _random_normal_clamped(
        rng, assumptions.annual_license_fee_mean, assumptions.annual_license_fee_std, 10, 150
    )
    big3_erosion = _random_normal_clamped(
        rng, assumptions.big3_tam_erosion_mean, assumptions.big3_tam_erosion_std, 0.0, 0.9
    )

    # Correlation: FDA approval → more HW demand (boost units by ~10%)
    if fda_approved:
        hw_boost_factor = 1.0 + _random_normal_clamped(rng, 0.10, 0.03, 0.0, 0.25)
        hw_result.total_revenue = round(hw_result.total_revenue * hw_boost_factor, 2)

    sw_input = SWRevenueInput(
        current_installations=assumptions.current_installations,
        fda_approved=fda_approved,
        fda_probability=assumptions.fda_probability,
        post_fda_annual_new=post_fda_new,
        annual_license_fee=license_fee,
        hw_bundle_ratio=assumptions.hw_bundle_ratio,
        big3_tam_erosion=big3_erosion,
    )
    sw_result = simulate_sw_revenue(sw_input)

    # --- Randomize Centers ---
    centers: list[CenterInput] = []
    for i in range(assumptions.center_count):
        monthly_cases = max(
            50,
            int(rng.normal(assumptions.center_monthly_cases_mean, assumptions.center_monthly_cases_std)),
        )
        rev_per_case = _random_normal_clamped(
            rng,
            assumptions.center_rev_per_case_mean,
            assumptions.center_rev_per_case_std,
            0.05,
            0.5,
        )
        # Stagger opening dates
        opened = date(2024, 6 + i * 4, 1) if (6 + i * 4) <= 12 else date(2025, (6 + i * 4) - 12, 1)
        centers.append(
            CenterInput(
                name=f"Center_{i + 1}",
                opened_date=opened,
                monthly_cases=monthly_cases,
                rev_per_case=rev_per_case,
            )
        )

    # Correlation: center expansion → HW demand (equipment supply)
    equip_rev = assumptions.equipment_supply_rev_per_center
    center_input = CenterRevenueInput(
        centers=centers,
        ramp_months=12,
        equipment_supply_rev_per_center=equip_rev,
    )
    center_result = simulate_center_revenue(center_input)

    # --- P&L ---
    cogs_ratio = _random_normal_clamped(
        rng, assumptions.cogs_ratio_mean, assumptions.cogs_ratio_std, 0.4, 0.85
    )
    sga_ratio = _random_normal_clamped(
        rng, assumptions.sga_ratio_mean, assumptions.sga_ratio_std, 0.08, 0.30
    )

    pl_input = PLInput(
        hw_revenue=hw_result.total_revenue,
        sw_revenue=sw_result.total,
        center_revenue=center_result.total,
        cogs_ratio=cogs_ratio,
        sga_ratio=sga_ratio,
        depreciation=assumptions.depreciation,
        tax_rate=assumptions.tax_rate,
        diluted_shares=assumptions.diluted_shares,
    )
    pl_result = calculate_pl(pl_input)

    # --- SOTP Valuation ---
    hw_ebitda_share = hw_result.total_revenue / pl_result.total_revenue if pl_result.total_revenue > 0 else 0.33
    center_ebitda_share = center_result.total / pl_result.total_revenue if pl_result.total_revenue > 0 else 0.33

    hw_ebitda = pl_result.ebitda * hw_ebitda_share
    center_ebitda = pl_result.ebitda * center_ebitda_share

    hw_multiple = _random_normal_clamped(
        rng, assumptions.hw_ev_ebitda_multiple_mean, assumptions.hw_ev_ebitda_multiple_std, 5, 25
    )
    sw_multiple = _random_normal_clamped(
        rng, assumptions.sw_ps_multiple_mean, assumptions.sw_ps_multiple_std, 5, 40
    )
    center_multiple = _random_normal_clamped(
        rng, assumptions.center_ev_ebitda_multiple_mean, assumptions.center_ev_ebitda_multiple_std, 5, 20
    )

    sotp_input = SOTPInput(
        hw_ebitda=hw_ebitda,
        sw_revenue=sw_result.total,
        center_ebitda=center_ebitda,
        hw_ev_ebitda_multiple=hw_multiple,
        sw_ps_multiple=sw_multiple,
        center_ev_ebitda_multiple=center_multiple,
        net_cash=assumptions.net_cash,
        diluted_shares=assumptions.diluted_shares,
    )
    sotp_result = calculate_sotp(sotp_input)

    return sotp_result.target_price


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def run_monte_carlo(
    base_assumptions: MonteCarloAssumptions | None = None,
    n_simulations: int = 1000,
    seed: int | None = None,
) -> MonteCarloResult:
    """Run Monte Carlo simulation to produce a target price distribution.

    Parameters
    ----------
    base_assumptions:
        Central assumptions with means and standard deviations.
        Uses defaults if None.
    n_simulations:
        Number of simulation iterations (default 1000).
    seed:
        Random seed for reproducibility.

    Returns
    -------
    MonteCarloResult with distribution statistics and all simulated prices.
    """
    if base_assumptions is None:
        base_assumptions = MonteCarloAssumptions()

    rng = np.random.default_rng(seed)

    target_prices: list[float] = []
    fda_approved_count = 0

    for i in range(n_simulations):
        try:
            # Track FDA approval for correlation reporting
            fda_draw = rng.random() < base_assumptions.fda_probability
            if fda_draw:
                fda_approved_count += 1

            price = _run_single(base_assumptions, rng)
            target_prices.append(price)
        except Exception as e:
            logger.warning("Simulation %d failed: %s", i, e)
            continue

    if not target_prices:
        return MonteCarloResult(
            n_simulations=n_simulations,
            target_prices=[],
            percentile_10=0,
            percentile_25=0,
            percentile_50=0,
            percentile_75=0,
            percentile_90=0,
            mean=0,
            std_dev=0,
            fda_approval_rate=0,
        )

    prices_arr = np.array(target_prices)

    return MonteCarloResult(
        n_simulations=len(target_prices),
        target_prices=[round(p, 0) for p in target_prices],
        percentile_10=round(float(np.percentile(prices_arr, 10)), 0),
        percentile_25=round(float(np.percentile(prices_arr, 25)), 0),
        percentile_50=round(float(np.percentile(prices_arr, 50)), 0),
        percentile_75=round(float(np.percentile(prices_arr, 75)), 0),
        percentile_90=round(float(np.percentile(prices_arr, 90)), 0),
        mean=round(float(np.mean(prices_arr)), 0),
        std_dev=round(float(np.std(prices_arr)), 0),
        fda_approval_rate=round(fda_approved_count / n_simulations, 4),
    )
