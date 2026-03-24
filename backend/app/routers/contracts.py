"""Contracts and pipeline summary router."""

from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class ContractOut(BaseModel):
    id: int
    disclosure_id: Optional[int] = None
    counterparty: Optional[str] = None
    product_type: Optional[str] = None
    amount: Optional[float] = None
    region: Optional[str] = None
    delivery_date: Optional[date] = None
    quantity: Optional[int] = None


class ContractListResponse(BaseModel):
    total: int
    items: list[ContractOut]


class PipelineByRegion(BaseModel):
    region: str
    total_amount: float
    contract_count: int


class PipelineByProduct(BaseModel):
    product_type: str
    total_amount: float
    contract_count: int


class PipelineSummary(BaseModel):
    total_pipeline_value: float
    total_contracts: int
    by_region: list[PipelineByRegion]
    by_product: list[PipelineByProduct]
    upcoming_deliveries: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/contracts", response_model=ContractListResponse)
async def list_contracts(
    region: Optional[str] = Query(None, description="Region filter"),
    product: Optional[str] = Query(None, description="Product type filter"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List contracts with optional region/product filters."""
    mock_items = [
        ContractOut(
            id=1,
            disclosure_id=1,
            counterparty="Tashkent Medical Center",
            product_type="MRI",
            amount=5500.0,
            region="CENTRAL_ASIA",
            delivery_date=date(2025, 6, 30),
            quantity=5,
        ),
        ContractOut(
            id=2,
            disclosure_id=None,
            counterparty="Lima National Hospital",
            product_type="CT",
            amount=3200.0,
            region="SOUTH_AMERICA",
            delivery_date=date(2025, 8, 15),
            quantity=3,
        ),
        ContractOut(
            id=3,
            counterparty="Jakarta Imaging Clinic",
            product_type="XRAY",
            amount=1800.0,
            region="SOUTHEAST_ASIA",
            delivery_date=date(2025, 5, 20),
            quantity=10,
        ),
    ]
    return ContractListResponse(total=len(mock_items), items=mock_items)


@router.get("/pipeline", response_model=PipelineSummary)
async def get_pipeline(db: AsyncSession = Depends(get_db)):
    """Get aggregated pipeline summary."""
    return PipelineSummary(
        total_pipeline_value=10500.0,
        total_contracts=3,
        by_region=[
            PipelineByRegion(region="CENTRAL_ASIA", total_amount=5500.0, contract_count=1),
            PipelineByRegion(region="SOUTH_AMERICA", total_amount=3200.0, contract_count=1),
            PipelineByRegion(region="SOUTHEAST_ASIA", total_amount=1800.0, contract_count=1),
        ],
        by_product=[
            PipelineByProduct(product_type="MRI", total_amount=5500.0, contract_count=1),
            PipelineByProduct(product_type="CT", total_amount=3200.0, contract_count=1),
            PipelineByProduct(product_type="XRAY", total_amount=1800.0, contract_count=1),
        ],
        upcoming_deliveries=3,
    )
