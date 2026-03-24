"""Revenue/earnings simulation router."""

from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()


# ── Request schemas ───────────────────────────────────────────────────────────

class HWProduct(BaseModel):
    product_type: str = Field(..., description="MRI, CT, XRAY, ULTRASOUND, DENTAL")
    units: int = Field(..., description="Annual unit shipments")
    asp: float = Field(..., description="Average selling price per unit (백만원)")
    growth_rate: float = Field(0.0, description="YoY unit growth rate (0.10 = 10%)")


class HWAssumptions(BaseModel):
    products: list[HWProduct]
    capacity_limit: int = Field(500, description="Max annual production capacity (units)")
    overseas_ratio: float = Field(0.7, description="Overseas revenue ratio")


class SWAssumptions(BaseModel):
    current_installations: int = Field(150, description="Current AI SW installed base")
    fda_approved: bool = Field(False, description="Whether FDA 510(k) is approved")
    fda_approval_probability: float = Field(0.6, description="Probability of FDA approval")
    post_fda_annual_new: int = Field(200, description="New installs/yr post-FDA in US")
    annual_license_fee: float = Field(50.0, description="Annual license fee per install (백만원)")
    hw_bundle_ratio: float = Field(0.3, description="Ratio of HW sales that bundle SW")
    big3_tam_erosion: float = Field(0.0, description="TAM erosion from Big-3 competition (0-1)")


class CenterUnit(BaseModel):
    name: str
    opened_date: str = Field(..., description="ISO date string, e.g. '2024-06-01'")
    monthly_cases: int = Field(500, description="Monthly examination cases")
    rev_per_case: float = Field(0.15, description="Revenue per case (백만원)")


class CenterAssumptions(BaseModel):
    centers: list[CenterUnit]
    equipment_supply_rev_per_center: float = Field(
        2000.0, description="Equipment supply revenue per center (백만원)"
    )


class FinancialAssumptions(BaseModel):
    cogs_ratio: float = Field(0.70, description="COGS / Revenue")
    sga_ratio: float = Field(0.18, description="SGA / Revenue")
    tax_rate: float = Field(0.22, description="Effective tax rate")
    diluted_shares: int = Field(48_000_000, description="Diluted shares outstanding")
    net_cash: float = Field(15000.0, description="Net cash position (백만원)")
    depreciation: float = Field(8000.0, description="Annual depreciation (백만원)")


class SimulationRequest(BaseModel):
    hw: HWAssumptions
    sw: SWAssumptions
    center: CenterAssumptions
    financial: FinancialAssumptions


# ── Response schemas ──────────────────────────────────────────────────────────

class HWSegmentBreakdown(BaseModel):
    product_type: str
    units: int
    revenue: float


class SWSegmentBreakdown(BaseModel):
    installed_base: int
    license_revenue: float
    bundle_revenue: float
    total: float


class CenterSegmentBreakdown(BaseModel):
    name: str
    case_revenue: float
    equipment_revenue: float
    total: float


class SimulationResponse(BaseModel):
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
    hw_breakdown: list[HWSegmentBreakdown]
    sw_breakdown: SWSegmentBreakdown
    center_breakdown: list[CenterSegmentBreakdown]


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.post("/simulate", response_model=SimulationResponse)
async def run_simulation(req: SimulationRequest):
    """Run revenue/earnings simulation based on user assumptions.

    Computes HW, SW, and Center segment revenues and rolls up to
    total revenue, operating income, net income, EPS, and EBITDA.
    """
    # ── HW revenue ────────────────────────────────────────────────────────
    hw_breakdown: list[HWSegmentBreakdown] = []
    hw_revenue = 0.0
    for p in req.hw.products:
        effective_units = min(p.units, req.hw.capacity_limit)
        rev = effective_units * p.asp
        hw_revenue += rev
        hw_breakdown.append(
            HWSegmentBreakdown(product_type=p.product_type, units=effective_units, revenue=rev)
        )

    # ── SW revenue ────────────────────────────────────────────────────────
    installed = req.sw.current_installations
    # Bundled installs from HW
    total_hw_units = sum(p.units for p in req.hw.products)
    bundle_new = int(total_hw_units * req.sw.hw_bundle_ratio)
    # FDA-related new installs (probability-weighted)
    fda_new = 0
    if req.sw.fda_approved:
        fda_new = req.sw.post_fda_annual_new
    else:
        fda_new = int(req.sw.post_fda_annual_new * req.sw.fda_approval_probability)
    total_installed = installed + bundle_new + fda_new
    erosion_factor = 1.0 - req.sw.big3_tam_erosion
    license_rev = total_installed * req.sw.annual_license_fee * erosion_factor
    bundle_rev = bundle_new * req.sw.annual_license_fee
    sw_revenue = license_rev + bundle_rev

    sw_breakdown = SWSegmentBreakdown(
        installed_base=total_installed,
        license_revenue=round(license_rev, 1),
        bundle_revenue=round(bundle_rev, 1),
        total=round(sw_revenue, 1),
    )

    # ── Center revenue ────────────────────────────────────────────────────
    center_breakdown: list[CenterSegmentBreakdown] = []
    center_revenue = 0.0
    for c in req.center.centers:
        case_rev = c.monthly_cases * 12 * c.rev_per_case
        equip_rev = req.center.equipment_supply_rev_per_center
        total_c = case_rev + equip_rev
        center_revenue += total_c
        center_breakdown.append(
            CenterSegmentBreakdown(
                name=c.name,
                case_revenue=round(case_rev, 1),
                equipment_revenue=round(equip_rev, 1),
                total=round(total_c, 1),
            )
        )

    # ── Roll-up ───────────────────────────────────────────────────────────
    total_revenue = hw_revenue + sw_revenue + center_revenue
    cogs = total_revenue * req.financial.cogs_ratio
    sga = total_revenue * req.financial.sga_ratio
    op_income = total_revenue - cogs - sga
    net_income = op_income * (1 - req.financial.tax_rate)
    eps = net_income / req.financial.diluted_shares if req.financial.diluted_shares else 0
    ebitda = op_income + req.financial.depreciation

    return SimulationResponse(
        hw_revenue=round(hw_revenue, 1),
        sw_revenue=round(sw_revenue, 1),
        center_revenue=round(center_revenue, 1),
        total_revenue=round(total_revenue, 1),
        cogs=round(cogs, 1),
        sga=round(sga, 1),
        op_income=round(op_income, 1),
        net_income=round(net_income, 1),
        eps=round(eps, 4),
        ebitda=round(ebitda, 1),
        hw_breakdown=hw_breakdown,
        sw_breakdown=sw_breakdown,
        center_breakdown=center_breakdown,
    )
