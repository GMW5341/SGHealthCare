"""Benchmark comparison router – peer company data (e.g. Airs Medical)."""

from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class FinancialMetrics(BaseModel):
    revenue: Optional[float] = None
    op_income: Optional[float] = None
    net_income: Optional[float] = None
    ebitda: Optional[float] = None
    gross_margin: Optional[float] = None
    op_margin: Optional[float] = None
    revenue_growth_yoy: Optional[float] = None


class ValuationMetrics(BaseModel):
    market_cap: Optional[float] = None
    ev: Optional[float] = None
    ev_ebitda: Optional[float] = None
    ps_ratio: Optional[float] = None
    pe_ratio: Optional[float] = None


class ProductPortfolio(BaseModel):
    name: str
    category: str  # HW, SW, Service
    fda_status: Optional[str] = None
    description: Optional[str] = None


class CompanyBenchmark(BaseModel):
    company: str
    ticker: Optional[str] = None
    description: str
    founded: Optional[int] = None
    hq: Optional[str] = None
    financials: FinancialMetrics
    valuation: ValuationMetrics
    products: list[ProductPortfolio] = []
    strengths: list[str] = []
    risks: list[str] = []


class BenchmarkComparison(BaseModel):
    target: CompanyBenchmark
    peers: list[CompanyBenchmark]
    insights: list[str] = Field(default_factory=list, description="Key comparison insights")


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/benchmark/airs", response_model=BenchmarkComparison)
async def get_airs_benchmark():
    """Return Airs Medical comparison data against SG Healthcare."""
    target = CompanyBenchmark(
        company="SG Healthcare",
        ticker="398120.KQ",
        description="MRI/CT 영상진단장비 제조 및 AI 의료영상 SW 개발 기업",
        founded=2010,
        hq="Seoul, South Korea",
        financials=FinancialMetrics(
            revenue=170000.0,
            op_income=12000.0,
            net_income=9000.0,
            ebitda=20000.0,
            gross_margin=0.30,
            op_margin=0.07,
            revenue_growth_yoy=0.15,
        ),
        valuation=ValuationMetrics(
            market_cap=350000.0,
            ev=335000.0,
            ev_ebitda=16.75,
            ps_ratio=2.06,
            pe_ratio=38.9,
        ),
        products=[
            ProductPortfolio(
                name="SGO-series MRI",
                category="HW",
                fda_status="Cleared",
                description="0.35T~1.5T MRI 시스템",
            ),
            ProductPortfolio(
                name="SwanVision AI",
                category="SW",
                fda_status="510(k) Pending",
                description="AI 기반 의료영상 분석 소프트웨어",
            ),
            ProductPortfolio(
                name="영상진단센터",
                category="Service",
                description="직영 영상진단센터 운영 (3개소)",
            ),
        ],
        strengths=[
            "자체 MRI 제조 역량 (국내 유일)",
            "HW+SW 번들 판매 시너지",
            "중앙아시아/동남아 신흥시장 선점",
            "영상진단센터를 통한 recurring revenue",
        ],
        risks=[
            "Big3 (Siemens/GE/Philips) 대비 브랜드 인지도 열위",
            "FDA 승인 불확실성",
            "환율 변동 리스크 (해외매출 70%+)",
        ],
    )

    airs = CompanyBenchmark(
        company="Airs Medical",
        ticker="N/A (Private → IPO 추진)",
        description="AI 기반 MRI 가속화 및 의료영상 분석 전문 기업",
        founded=2019,
        hq="Seoul, South Korea",
        financials=FinancialMetrics(
            revenue=15000.0,
            op_income=-20000.0,
            net_income=-22000.0,
            ebitda=-18000.0,
            gross_margin=0.75,
            op_margin=-1.33,
            revenue_growth_yoy=1.50,
        ),
        valuation=ValuationMetrics(
            market_cap=500000.0,
            ev=480000.0,
            ev_ebitda=None,
            ps_ratio=33.3,
            pe_ratio=None,
        ),
        products=[
            ProductPortfolio(
                name="SwiftMR",
                category="SW",
                fda_status="FDA Cleared",
                description="AI MRI 가속화 솔루션 (촬영 시간 50% 단축)",
            ),
            ProductPortfolio(
                name="SwiftCT",
                category="SW",
                fda_status="FDA Cleared",
                description="AI CT 저선량 영상 복원",
            ),
        ],
        strengths=[
            "FDA 클리어 다수 보유 (SwiftMR, SwiftCT)",
            "글로벌 빅3 병원 레퍼런스",
            "높은 매출 성장률 (150% YoY)",
            "Pure-play AI → 높은 밸류에이션 프리미엄",
        ],
        risks=[
            "적자 지속 (영업적자율 -133%)",
            "하드웨어 자체 제조 역량 없음",
            "경쟁 심화 (Subtle Medical, Arterys 등)",
            "IPO 이후 밸류에이션 유지 불확실",
        ],
    )

    insights = [
        "SG Healthcare는 HW+SW 수직계열화로 번들 판매 시너지가 핵심 차별점",
        "Airs Medical은 Pure AI로 높은 P/S (33x vs SG 2x) → FDA 승인 시 SG의 SW 밸류 리레이팅 가능",
        "SG Healthcare의 영상진단센터는 recurring revenue 모델로 안정성 제공",
        "Airs Medical 대비 SG Healthcare는 수익성에서 우위 (흑자 vs 적자)",
        "FDA 510(k) 승인 여부가 두 회사 모두의 밸류에이션 핵심 변수",
    ]

    return BenchmarkComparison(target=target, peers=[airs], insights=insights)
