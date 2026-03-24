"""Financial data query router."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class FinancialRecord(BaseModel):
    id: int
    period: str
    revenue: Optional[float] = None
    op_income: Optional[float] = None
    net_income: Optional[float] = None
    total_assets: Optional[float] = None
    total_debt: Optional[float] = None
    equity: Optional[float] = None
    depreciation: Optional[float] = None
    capex: Optional[float] = None
    cogs: Optional[float] = None
    sga: Optional[float] = None
    shares_outstanding: Optional[int] = None


class FinancialListResponse(BaseModel):
    total: int
    items: list[FinancialRecord]


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/financials", response_model=FinancialListResponse)
async def get_financials(
    period: Optional[str] = Query(None, description="Filter by period, e.g. '2024Q3' or '2024' for full year"),
    from_period: Optional[str] = Query(None, description="Start period inclusive, e.g. '2023Q1'"),
    to_period: Optional[str] = Query(None, description="End period inclusive, e.g. '2024Q4'"),
    db: AsyncSession = Depends(get_db),
):
    """Query financial records by period."""
    mock_items = [
        FinancialRecord(
            id=1,
            period="2024Q3",
            revenue=45200.0,
            op_income=3800.0,
            net_income=2900.0,
            total_assets=180000.0,
            total_debt=52000.0,
            equity=128000.0,
            depreciation=2100.0,
            capex=3500.0,
            cogs=31640.0,
            sga=9760.0,
            shares_outstanding=45_000_000,
        ),
        FinancialRecord(
            id=2,
            period="2024Q2",
            revenue=42800.0,
            op_income=3200.0,
            net_income=2400.0,
            total_assets=175000.0,
            total_debt=50000.0,
            equity=125000.0,
            depreciation=2000.0,
            capex=3200.0,
            cogs=30000.0,
            sga=9600.0,
            shares_outstanding=45_000_000,
        ),
        FinancialRecord(
            id=3,
            period="2024Q1",
            revenue=39500.0,
            op_income=2600.0,
            net_income=1900.0,
            total_assets=170000.0,
            total_debt=48000.0,
            equity=122000.0,
            depreciation=1900.0,
            capex=2800.0,
            cogs=27650.0,
            sga=9250.0,
            shares_outstanding=45_000_000,
        ),
    ]
    return FinancialListResponse(total=len(mock_items), items=mock_items)
