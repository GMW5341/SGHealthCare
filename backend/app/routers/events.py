"""Event tracker router – FDA timeline, center status, key catalysts."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class EventItem(BaseModel):
    id: int
    name: str
    category: str = Field(..., description="FDA, CENTER, CONTRACT, FINANCIAL, REGULATORY, PRODUCT")
    status: str = Field(..., description="PENDING, IN_PROGRESS, COMPLETED, DELAYED, CANCELLED")
    description: Optional[str] = None
    expected_date: Optional[date] = None
    actual_date: Optional[date] = None
    probability: Optional[float] = Field(None, description="Estimated success probability (0-1)")
    ev_impact_success: Optional[float] = Field(None, description="EV impact on success (백만원)")
    ev_impact_failure: Optional[float] = Field(None, description="EV impact on failure (백만원)")
    source: Optional[str] = None
    notes: Optional[str] = None


class EventCategory(BaseModel):
    category: str
    count: int
    items: list[EventItem]


class EventTrackerResponse(BaseModel):
    total: int
    categories: list[EventCategory]
    upcoming: list[EventItem] = Field(default_factory=list, description="Next 3-5 upcoming events")


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/events", response_model=EventTrackerResponse)
async def get_events(
    category: Optional[str] = Query(None, description="Filter by category: FDA, CENTER, CONTRACT, etc."),
    status: Optional[str] = Query(None, description="Filter by status: PENDING, IN_PROGRESS, COMPLETED, etc."),
):
    """Return event tracker data: FDA timeline, center status, key catalysts."""
    all_events = [
        # FDA events
        EventItem(
            id=1,
            name="SwanVision AI FDA 510(k) 신청",
            category="FDA",
            status="COMPLETED",
            description="AI 의료영상 분석 SW FDA 510(k) 사전심사 신청 완료",
            expected_date=date(2025, 2, 15),
            actual_date=date(2025, 2, 15),
            probability=1.0,
            source="DART 공시 20250215",
        ),
        EventItem(
            id=2,
            name="SwanVision AI FDA 510(k) 승인",
            category="FDA",
            status="PENDING",
            description="FDA 510(k) 최종 승인 대기. 평균 심사기간 6~12개월.",
            expected_date=date(2026, 2, 28),
            probability=0.60,
            ev_impact_success=80000.0,
            ev_impact_failure=-10000.0,
            source="애널리스트 추정",
            notes="승인 시 미국 시장 진출 → SW 매출 급증 기대",
        ),
        EventItem(
            id=3,
            name="MRI FDA 510(k) 갱신",
            category="FDA",
            status="COMPLETED",
            description="SGO-series 1.5T MRI FDA 클리어런스 갱신",
            actual_date=date(2024, 8, 20),
            probability=1.0,
            source="FDA 510(k) database",
        ),
        # Center events
        EventItem(
            id=4,
            name="영상진단센터 4호점 개설",
            category="CENTER",
            status="IN_PROGRESS",
            description="수도권 4호점 영상진단센터 신규 개설 추진 중",
            expected_date=date(2026, 6, 1),
            probability=0.80,
            ev_impact_success=5000.0,
            ev_impact_failure=0.0,
            notes="부지 확보 완료, 인허가 진행 중",
        ),
        EventItem(
            id=5,
            name="영상진단센터 3호점 운영 안정화",
            category="CENTER",
            status="IN_PROGRESS",
            description="3호점 월간 검사건수 목표(500건) 달성 추진",
            expected_date=date(2026, 3, 31),
            probability=0.90,
            ev_impact_success=2000.0,
            notes="현재 월 350건 → 목표 500건",
        ),
        # Contract events
        EventItem(
            id=6,
            name="우즈베키스탄 MRI 추가 수주",
            category="CONTRACT",
            status="PENDING",
            description="우즈베키스탄 보건부 2차 MRI 공급 계약 추진",
            expected_date=date(2026, 5, 15),
            probability=0.65,
            ev_impact_success=8000.0,
            ev_impact_failure=0.0,
            source="IR 미팅",
        ),
        EventItem(
            id=7,
            name="인도네시아 CT 입찰",
            category="CONTRACT",
            status="IN_PROGRESS",
            description="자카르타 국립병원 CT 장비 교체 입찰 참여",
            expected_date=date(2026, 4, 30),
            probability=0.40,
            ev_impact_success=5000.0,
            ev_impact_failure=0.0,
            source="수출입은행 정보",
        ),
        # Financial events
        EventItem(
            id=8,
            name="2025 연간 실적 발표",
            category="FINANCIAL",
            status="PENDING",
            description="2025년 연간 실적 공시 (매출/영업이익 컨센서스 상회 여부)",
            expected_date=date(2026, 3, 31),
            probability=1.0,
            notes="컨센서스: 매출 1,900억, 영업이익 150억",
        ),
    ]

    # Apply filters
    filtered = all_events
    if category:
        filtered = [e for e in filtered if e.category == category]
    if status:
        filtered = [e for e in filtered if e.status == status]

    # Group by category
    cat_map: dict[str, list[EventItem]] = {}
    for e in filtered:
        cat_map.setdefault(e.category, []).append(e)

    categories = [
        EventCategory(category=cat, count=len(items), items=items)
        for cat, items in cat_map.items()
    ]

    # Upcoming: pending/in-progress events sorted by expected_date
    upcoming = sorted(
        [e for e in filtered if e.status in ("PENDING", "IN_PROGRESS") and e.expected_date],
        key=lambda e: e.expected_date,  # type: ignore[arg-type]
    )[:5]

    return EventTrackerResponse(
        total=len(filtered),
        categories=categories,
        upcoming=upcoming,
    )
