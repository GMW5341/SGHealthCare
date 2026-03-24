"""Guardrail router – static variable tooltips and LLM Q&A."""

from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class TooltipData(BaseModel):
    variable: str
    label: str
    description: str
    unit: Optional[str] = None
    default_value: Optional[float] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    source: Optional[str] = None


class StaticResponse(BaseModel):
    items: list[TooltipData]


class AskRequest(BaseModel):
    question: str = Field(..., description="User question about SG Healthcare / assumptions")
    context: Optional[str] = Field(None, description="Optional context from current UI state")


class AskResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list, description="Source references used")
    disclaimer: str = "본 응답은 투자 자문이 아닙니다. 투자 판단의 최종 책임은 사용자에게 있습니다."


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/static", response_model=StaticResponse)
async def get_static_tooltips(
    variable: Optional[str] = Query(None, description="Filter by variable name"),
):
    """Return variable name to tooltip mapping for the UI."""
    all_tooltips = [
        TooltipData(
            variable="hw_capacity_limit",
            label="HW 생산 Capa",
            description="연간 최대 하드웨어 생산 가능 대수. 현재 공장 기준 약 500대/년.",
            unit="대/년",
            default_value=500,
            min_value=100,
            max_value=1000,
            source="2024 사업보고서",
        ),
        TooltipData(
            variable="overseas_ratio",
            label="해외 매출 비중",
            description="전체 HW 매출 중 해외 매출 비중. 중앙아시아·동남아 중심 확대 중.",
            unit="%",
            default_value=70,
            min_value=0,
            max_value=100,
            source="2024Q3 분기보고서",
        ),
        TooltipData(
            variable="fda_approval_probability",
            label="FDA 승인 확률",
            description="AI SW의 미국 FDA 510(k) 승인 확률. SwanVision AI 기준.",
            unit="%",
            default_value=60,
            min_value=0,
            max_value=100,
            source="애널리스트 컨센서스",
        ),
        TooltipData(
            variable="cogs_ratio",
            label="매출원가율",
            description="매출 대비 매출원가(COGS) 비율. HW 중심이라 70% 내외.",
            unit="%",
            default_value=70,
            min_value=50,
            max_value=90,
            source="최근 4분기 평균",
        ),
        TooltipData(
            variable="sga_ratio",
            label="판관비율",
            description="매출 대비 판매관리비(SGA) 비율.",
            unit="%",
            default_value=18,
            min_value=10,
            max_value=30,
            source="최근 4분기 평균",
        ),
        TooltipData(
            variable="wacc",
            label="WACC",
            description="가중평균자본비용. 중소형 의료기기 업체 특성상 10% 내외.",
            unit="%",
            default_value=10,
            min_value=5,
            max_value=20,
            source="산출 기본값",
        ),
        TooltipData(
            variable="hw_ev_ebitda",
            label="HW EV/EBITDA 멀티플",
            description="HW 사업부 EV/EBITDA 적용 배수. 글로벌 의료기기 peer 평균 참고.",
            unit="x",
            default_value=12.0,
            min_value=5.0,
            max_value=25.0,
            source="Bloomberg peer median",
        ),
        TooltipData(
            variable="sw_ps",
            label="SW P/S 멀티플",
            description="AI SW 사업부 Price/Sales 적용 배수. 의료AI SaaS peer 참고.",
            unit="x",
            default_value=15.0,
            min_value=5.0,
            max_value=40.0,
            source="의료AI 상장사 평균",
        ),
        TooltipData(
            variable="big3_tam_erosion",
            label="Big3 TAM 잠식률",
            description="Siemens/GE/Philips 자체 AI 출시 시 TAM 잠식 비율.",
            unit="%",
            default_value=0,
            min_value=0,
            max_value=50,
            source="시나리오 가정",
        ),
    ]

    if variable:
        all_tooltips = [t for t in all_tooltips if t.variable == variable]

    return StaticResponse(items=all_tooltips)


@router.post("/ask", response_model=AskResponse)
async def ask_guardrail(req: AskRequest):
    """Answer a user question using the knowledge base (LLM-backed).

    Stub implementation returns a canned response.
    Actual implementation will call an LLM with RAG over the knowledge base.
    """
    # Placeholder – will be replaced with actual LLM + RAG service call
    try:
        from app.services import guardrail_service
        return await guardrail_service.answer(req.question, req.context)
    except (ImportError, AttributeError):
        pass

    return AskResponse(
        answer=(
            f"'{req.question}'에 대한 답변입니다 (stub).\n\n"
            "에스지헬스케어는 MRI·CT 등 영상진단장비와 AI 기반 의료영상 소프트웨어를 "
            "개발·제조하는 기업입니다. 현재 중앙아시아·동남아를 중심으로 해외 매출을 확대하고 있으며, "
            "미국 FDA 510(k) 인허가를 추진 중입니다. "
            "자세한 분석은 시뮬레이션 탭에서 가정을 조정하여 확인하실 수 있습니다."
        ),
        sources=["2024 사업보고서", "2024Q3 분기보고서", "DART 공시"],
    )
