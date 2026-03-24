"""3-axis revenue simulation engine for SG Healthcare valuation.

All monetary values in 백만원 (millions of KRW).
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Input / Output schemas
# ---------------------------------------------------------------------------

# --- HW (Hardware) Revenue ---


class HWProduct(BaseModel):
    """Single hardware product line."""

    product_type: str = Field(..., description="MRI / CT / XRAY / ULTRASOUND / DENTAL")
    units: int = Field(..., ge=0, description="판매 대수")
    asp: float = Field(..., ge=0, description="평균 판매 단가 (백만원)")
    growth_rate: float = Field(0.0, description="YoY 성장률 (0.10 = 10 %)")


class HWRevenueInput(BaseModel):
    products: list[HWProduct]
    capacity_limit: float = Field(..., ge=0, description="공장 생산능력 상한 (백만원)")
    overseas_ratio: float = Field(0.0, ge=0, le=1, description="해외 매출 비중")


class HWProductResult(BaseModel):
    product_type: str
    units: int
    asp: float
    growth_rate: float
    revenue: float  # units × ASP × (1 + growth_rate)


class HWRevenueOutput(BaseModel):
    total_revenue: float
    domestic_revenue: float
    overseas_revenue: float
    per_product: list[HWProductResult]
    capacity_capped: bool


# --- SW (IAI) Revenue ---


class SWRevenueInput(BaseModel):
    current_installations: int = Field(..., ge=0, description="현재 설치 기수")
    fda_approved: bool = Field(False, description="FDA 승인 여부")
    fda_probability: float = Field(0.0, ge=0, le=1, description="FDA 승인 확률")
    post_fda_annual_new: int = Field(0, ge=0, description="FDA 승인 후 연간 신규 설치 대수")
    annual_license_fee: float = Field(0.0, ge=0, description="연간 라이선스 수수료 (백만원)")
    hw_bundle_ratio: float = Field(
        0.0, ge=0, le=1, description="자사 장비 번들 비율 (FDA 미승인 시)"
    )
    big3_tam_erosion: float = Field(
        0.0, ge=0, le=1, description="Big3 번들링 TAM 잠식률"
    )


class SWRevenueOutput(BaseModel):
    installed_base: float
    license_revenue: float
    bundle_revenue: float
    total: float
    fda_status: str  # "approved" | "pending"


# --- Center Revenue ---


class CenterInput(BaseModel):
    name: str
    opened_date: date
    monthly_cases: int = Field(..., ge=0, description="월 검진 건수")
    rev_per_case: float = Field(..., ge=0, description="건당 매출 (백만원)")


class CenterRevenueInput(BaseModel):
    centers: list[CenterInput]
    ramp_months: int = Field(12, ge=1, description="Ramp-up 기간 (개월)")
    equipment_supply_rev_per_center: float = Field(
        0.0, ge=0, description="센터당 장비 공급 매출 (백만원)"
    )
    reference_date: Optional[date] = Field(
        None, description="기준일 (None이면 오늘)"
    )


class CenterDetail(BaseModel):
    name: str
    months_since_opening: int
    ramp_factor: float
    annual_service_revenue: float
    equipment_revenue: float


class CenterRevenueOutput(BaseModel):
    service_revenue: float
    equipment_revenue: float
    total: float
    per_center: list[CenterDetail]


# --- Integrated P&L ---


class PLInput(BaseModel):
    hw_revenue: float = Field(0.0, ge=0)
    sw_revenue: float = Field(0.0, ge=0)
    center_revenue: float = Field(0.0, ge=0)
    cogs_ratio: float = Field(0.65, ge=0, le=1, description="매출원가율")
    sga_ratio: float = Field(0.15, ge=0, le=1, description="판관비율")
    depreciation: float = Field(0.0, ge=0, description="감가상각비 (백만원)")
    tax_rate: float = Field(0.22, ge=0, le=1, description="법인세율")
    diluted_shares: float = Field(..., gt=0, description="희석 주식수 (백만주)")


class PLOutput(BaseModel):
    total_revenue: float
    cogs: float
    gross_profit: float
    sga: float
    operating_income: float
    ebitda: float
    net_income: float
    eps: float  # 원 단위 (백만원 ÷ 백만주 = 원)
    gross_margin: float
    operating_margin: float
    net_margin: float


# ---------------------------------------------------------------------------
# Simulation engine
# ---------------------------------------------------------------------------


def simulate_hw_revenue(inp: HWRevenueInput) -> HWRevenueOutput:
    """Calculate hardware revenue across product lines, capped at capacity."""

    per_product: list[HWProductResult] = []
    raw_total = 0.0

    for p in inp.products:
        rev = p.units * p.asp * (1 + p.growth_rate)
        per_product.append(
            HWProductResult(
                product_type=p.product_type,
                units=p.units,
                asp=p.asp,
                growth_rate=p.growth_rate,
                revenue=round(rev, 2),
            )
        )
        raw_total += rev

    capacity_capped = raw_total > inp.capacity_limit
    total_revenue = min(raw_total, inp.capacity_limit)

    # If capped, scale down proportionally
    if capacity_capped and raw_total > 0:
        scale = inp.capacity_limit / raw_total
        for pr in per_product:
            pr.revenue = round(pr.revenue * scale, 2)

    overseas = round(total_revenue * inp.overseas_ratio, 2)
    domestic = round(total_revenue - overseas, 2)

    return HWRevenueOutput(
        total_revenue=round(total_revenue, 2),
        domestic_revenue=domestic,
        overseas_revenue=overseas,
        per_product=per_product,
        capacity_capped=capacity_capped,
    )


def simulate_sw_revenue(inp: SWRevenueInput) -> SWRevenueOutput:
    """Calculate IAI software revenue based on FDA status and installed base."""

    if inp.fda_approved:
        # FDA approved: expand beyond self-equipment
        installed_base = inp.current_installations + inp.post_fda_annual_new * (
            1 - inp.big3_tam_erosion
        )
        license_revenue = round(installed_base * inp.annual_license_fee, 2)
        bundle_revenue = 0.0
    else:
        # Not approved: self-equipment bundle only
        installed_base = inp.current_installations * inp.hw_bundle_ratio
        bundle_revenue = round(installed_base * inp.annual_license_fee, 2)
        license_revenue = 0.0

    total = round(license_revenue + bundle_revenue, 2)

    return SWRevenueOutput(
        installed_base=round(installed_base, 2),
        license_revenue=license_revenue,
        bundle_revenue=bundle_revenue,
        total=total,
        fda_status="approved" if inp.fda_approved else "pending",
    )


def simulate_center_revenue(inp: CenterRevenueInput) -> CenterRevenueOutput:
    """Calculate diagnostic center revenue with linear ramp-up."""

    ref = inp.reference_date or date.today()
    per_center: list[CenterDetail] = []
    total_service = 0.0
    total_equipment = 0.0

    for c in inp.centers:
        delta = (ref.year - c.opened_date.year) * 12 + (
            ref.month - c.opened_date.month
        )
        months_since = max(delta, 0)

        # Linear ramp: 0→1 over ramp_months
        ramp = min(months_since / inp.ramp_months, 1.0) if inp.ramp_months > 0 else 1.0

        annual_service = round(c.monthly_cases * ramp * c.rev_per_case * 12, 2)
        equip_rev = inp.equipment_supply_rev_per_center

        per_center.append(
            CenterDetail(
                name=c.name,
                months_since_opening=months_since,
                ramp_factor=round(ramp, 4),
                annual_service_revenue=annual_service,
                equipment_revenue=round(equip_rev, 2),
            )
        )
        total_service += annual_service
        total_equipment += equip_rev

    return CenterRevenueOutput(
        service_revenue=round(total_service, 2),
        equipment_revenue=round(total_equipment, 2),
        total=round(total_service + total_equipment, 2),
        per_center=per_center,
    )


def calculate_pl(inp: PLInput) -> PLOutput:
    """Build an integrated P&L from the three revenue axes."""

    total_revenue = inp.hw_revenue + inp.sw_revenue + inp.center_revenue
    cogs = round(total_revenue * inp.cogs_ratio, 2)
    gross_profit = round(total_revenue - cogs, 2)
    sga = round(total_revenue * inp.sga_ratio, 2)
    operating_income = round(gross_profit - sga, 2)
    ebitda = round(operating_income + inp.depreciation, 2)
    net_income = round(operating_income * (1 - inp.tax_rate), 2)
    # diluted_shares is in 백만주; revenue/income in 백만원 → EPS in 원
    eps = round(net_income / inp.diluted_shares, 2)

    def _margin(part: float) -> float:
        return round(part / total_revenue, 4) if total_revenue else 0.0

    return PLOutput(
        total_revenue=round(total_revenue, 2),
        cogs=cogs,
        gross_profit=gross_profit,
        sga=sga,
        operating_income=operating_income,
        ebitda=ebitda,
        net_income=net_income,
        eps=eps,
        gross_margin=_margin(gross_profit),
        operating_margin=_margin(operating_income),
        net_margin=_margin(net_income),
    )
