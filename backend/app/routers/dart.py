"""DART disclosure sync and query router."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

router = APIRouter()


# ── Response schemas ──────────────────────────────────────────────────────────

class DomainTagOut(BaseModel):
    product_type: str
    region: str
    event_type: str
    amount: Optional[float] = None
    quantity: Optional[int] = None
    counterparty: Optional[str] = None
    confidence: float = 0.0


class DisclosureOut(BaseModel):
    id: int
    rcept_no: str
    disclosure_type: Optional[str] = None
    title: str
    filed_at: datetime
    domain_tags: list[DomainTagOut] = []


class SyncResult(BaseModel):
    status: str
    new_disclosures: int
    message: str


class DisclosureListResponse(BaseModel):
    total: int
    items: list[DisclosureOut]


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/sync", response_model=SyncResult)
async def trigger_dart_sync(db: AsyncSession = Depends(get_db)):
    """Trigger a DART disclosure sync for SG Healthcare."""
    # Placeholder – actual service will poll DART OpenAPI
    return SyncResult(
        status="ok",
        new_disclosures=0,
        message="Sync complete (stub). No new disclosures fetched.",
    )


@router.get("/disclosures", response_model=DisclosureListResponse)
async def list_disclosures(
    type: Optional[str] = Query(None, description="Disclosure type filter"),
    product: Optional[str] = Query(None, description="Product type: MRI, CT, XRAY, AI_SW, etc."),
    region: Optional[str] = Query(None, description="Region: CENTRAL_ASIA, SOUTHEAST_ASIA, etc."),
    event: Optional[str] = Query(None, description="Event type: FDA, CENTER, CONTRACT, etc."),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List DART disclosures with domain-tag filters."""
    # Stub mock data
    mock_items = [
        DisclosureOut(
            id=1,
            rcept_no="20250301000123",
            disclosure_type="단일판매·공급계약체결",
            title="단일판매·공급계약체결 (우즈베키스탄 MRI 5대)",
            filed_at=datetime(2025, 3, 1, 9, 0),
            domain_tags=[
                DomainTagOut(
                    product_type="MRI",
                    region="CENTRAL_ASIA",
                    event_type="CONTRACT",
                    amount=5500.0,
                    quantity=5,
                    counterparty="Tashkent Medical Center",
                    confidence=0.92,
                )
            ],
        ),
        DisclosureOut(
            id=2,
            rcept_no="20250215000456",
            disclosure_type="기타주요경영사항",
            title="미국 FDA 510(k) AI 소프트웨어 신청",
            filed_at=datetime(2025, 2, 15, 14, 30),
            domain_tags=[
                DomainTagOut(
                    product_type="AI_SW",
                    region="NORTH_AMERICA",
                    event_type="FDA",
                    confidence=0.88,
                )
            ],
        ),
    ]
    return DisclosureListResponse(total=len(mock_items), items=mock_items)
