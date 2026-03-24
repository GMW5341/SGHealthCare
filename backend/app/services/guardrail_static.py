"""Static guardrail data for each simulation variable.

Provides recommended ranges, data sources, and Korean-language descriptions
for every adjustable assumption in the SG Healthcare valuation model.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------


class RecommendedRange(BaseModel):
    low: float
    high: float
    unit: str


class GuardrailEntry(BaseModel):
    variable: str
    label_ko: str
    description: str
    recommended_range: RecommendedRange
    data_sources: list[str]
    last_updated: str


# ---------------------------------------------------------------------------
# Static guardrail registry
# ---------------------------------------------------------------------------

STATIC_GUARDRAILS: dict[str, GuardrailEntry] = {
    "fda_probability": GuardrailEntry(
        variable="fda_probability",
        label_ko="FDA 승인 확률",
        description=(
            "AI 의료영상 소프트웨어의 미국 FDA 510(k) 승인 확률. "
            "De Novo 경로 대비 510(k) 경로의 역대 승인률과 "
            "최근 AI/ML 기반 의료기기 승인 추세를 반영한 범위."
        ),
        recommended_range=RecommendedRange(low=60, high=80, unit="%"),
        data_sources=[
            "FDA AI/ML-Based SaaMD Action Summary",
            "FDA 510(k) historical approval statistics",
            "애널리스트 컨센서스",
        ],
        last_updated="2025-03-01",
    ),
    "mri_asp": GuardrailEntry(
        variable="mri_asp",
        label_ko="MRI 평균판매단가",
        description=(
            "INVICTUS 1.5T MRI 시스템의 평균 판매 단가. "
            "수출 지역, 사양, 번들 옵션에 따라 변동. "
            "중앙아시아 수출 기준 FOB 가격 참고."
        ),
        recommended_range=RecommendedRange(low=300, high=500, unit="백만원"),
        data_sources=[
            "DART 단일판매·공급계약 공시",
            "INVICTUS 1.5T 제품 카탈로그",
            "수출 계약 실적",
        ],
        last_updated="2025-03-01",
    ),
    "center_monthly_cases": GuardrailEntry(
        variable="center_monthly_cases",
        label_ko="센터 월간 검진 건수 (초기)",
        description=(
            "해외 영상진단센터의 월간 검진 건수 초기 추정치. "
            "알마티 센터 초기 운영 데이터 및 현지 시장 수요 기반. "
            "Ramp-up 기간 경과 후 안정화 건수 기준."
        ),
        recommended_range=RecommendedRange(low=200, high=400, unit="건/월"),
        data_sources=[
            "알마티 센터 운영 실적",
            "카자흐스탄 영상진단 시장 분석",
        ],
        last_updated="2025-03-01",
    ),
    "adoption_barrier_rate": GuardrailEntry(
        variable="adoption_barrier_rate",
        label_ko="AI SW 유효 활용률 장벽",
        description=(
            "AI 의료영상 소프트웨어의 실제 유효 활용률. "
            "설치 대비 실제 활용 비율로, 의료진 수용도·워크플로우 통합·규제 "
            "등의 장벽을 반영. 높을수록 활용률이 낮음."
        ),
        recommended_range=RecommendedRange(low=60, high=80, unit="%"),
        data_sources=[
            "의료 AI 도입 사례 연구",
            "글로벌 의료영상 AI 활용률 보고서",
        ],
        last_updated="2025-03-01",
    ),
    "big3_tam_erosion": GuardrailEntry(
        variable="big3_tam_erosion",
        label_ko="Big3 TAM 잠식률",
        description=(
            "Philips, Siemens Healthineers, GE Healthcare의 자체 AI 솔루션 "
            "번들링으로 인한 전체 시장(TAM) 잠식 비율. "
            "Big3가 자사 장비에 AI를 번들로 제공 시 독립 AI SW 시장 축소 정도."
        ),
        recommended_range=RecommendedRange(low=40, high=60, unit="%"),
        data_sources=[
            "Philips HealthSuite Imaging 로드맵",
            "Siemens AI-Rad Companion 출시 현황",
            "GE Edison AI 플랫폼 분석",
        ],
        last_updated="2025-03-01",
    ),
    "factory_capacity": GuardrailEntry(
        variable="factory_capacity",
        label_ko="공장 생산능력",
        description=(
            "연간 최대 하드웨어(MRI·CT·X-ray) 생산 가능 대수. "
            "현재 공장 기준 생산능력 및 증설 타임라인 반영. "
            "증설 시 6~12개월 리드타임 고려 필요."
        ),
        recommended_range=RecommendedRange(low=400, high=600, unit="대/년"),
        data_sources=[
            "2024 사업보고서 생산능력 항목",
            "공장 증설 계획 IR 자료",
        ],
        last_updated="2025-03-01",
    ),
    "xray_annual_units": GuardrailEntry(
        variable="xray_annual_units",
        label_ko="X-ray 연간 판매 대수",
        description=(
            "X-ray 장비의 연간 판매 대수. "
            "국내외 수요와 생산능력을 반영한 추정 범위."
        ),
        recommended_range=RecommendedRange(low=100, high=200, unit="대/년"),
        data_sources=[
            "DART 분기보고서 제품별 매출",
            "의료기기 수출 통계",
        ],
        last_updated="2025-03-01",
    ),
    "ct_mri_annual_units": GuardrailEntry(
        variable="ct_mri_annual_units",
        label_ko="CT·MRI 연간 판매 대수",
        description=(
            "CT 및 MRI 장비의 연간 합산 판매 대수. "
            "고가 장비로 수주-납품 리드타임이 길어 변동성 존재."
        ),
        recommended_range=RecommendedRange(low=50, high=150, unit="대/년"),
        data_sources=[
            "DART 단일판매·공급계약 공시",
            "IR 자료 수주 현황",
        ],
        last_updated="2025-03-01",
    ),
    "overseas_ratio": GuardrailEntry(
        variable="overseas_ratio",
        label_ko="해외 매출 비중",
        description=(
            "전체 HW 매출 중 해외 매출 비중. "
            "중앙아시아·동남아·CIS 지역 중심 수출 확대 추세 반영."
        ),
        recommended_range=RecommendedRange(low=60, high=80, unit="%"),
        data_sources=[
            "2024Q3 분기보고서 지역별 매출",
            "수출 계약 실적",
        ],
        last_updated="2025-03-01",
    ),
    "ct_mri_mix_ratio": GuardrailEntry(
        variable="ct_mri_mix_ratio",
        label_ko="CT:MRI 믹스 비율",
        description=(
            "CT와 MRI 판매 대수의 비율 (CT 비중). "
            "MRI가 고단가이나 CT가 범용성이 높아 시장별 수요 상이."
        ),
        recommended_range=RecommendedRange(low=30, high=50, unit="% (CT 비중)"),
        data_sources=[
            "제품별 판매 실적",
            "글로벌 영상진단장비 시장 보고서",
        ],
        last_updated="2025-03-01",
    ),
    "sw_annual_license_fee": GuardrailEntry(
        variable="sw_annual_license_fee",
        label_ko="SW 연간 라이선스 수수료",
        description=(
            "AI 의료영상 소프트웨어의 설치당 연간 라이선스 수수료. "
            "SaaS 모델 기준이며, 영구 라이선스 대비 할인 적용 가능."
        ),
        recommended_range=RecommendedRange(low=30, high=80, unit="백만원/대/년"),
        data_sources=[
            "의료 AI SaaS 가격 벤치마크",
            "SwanVision AI 가격 정책",
        ],
        last_updated="2025-03-01",
    ),
    "post_fda_annual_new": GuardrailEntry(
        variable="post_fda_annual_new",
        label_ko="FDA 승인 후 연간 신규 설치",
        description=(
            "FDA 510(k) 승인 후 미국 시장 중심 연간 신규 AI SW 설치 대수. "
            "미국 영상의학과 시장 규모 및 경쟁 환경 반영."
        ),
        recommended_range=RecommendedRange(low=100, high=300, unit="대/년"),
        data_sources=[
            "미국 영상진단 시장 규모",
            "FDA 승인 AI/ML 기기 도입 추이",
        ],
        last_updated="2025-03-01",
    ),
    "center_rev_per_case": GuardrailEntry(
        variable="center_rev_per_case",
        label_ko="센터 건당 매출",
        description=(
            "영상진단센터의 검진 1건당 매출. "
            "MRI/CT 검진 종류 및 현지 수가에 따라 변동."
        ),
        recommended_range=RecommendedRange(low=0.1, high=0.3, unit="백만원/건"),
        data_sources=[
            "알마티 센터 수가 기준",
            "중앙아시아 영상진단 수가 조사",
        ],
        last_updated="2025-03-01",
    ),
    "center_bep_months": GuardrailEntry(
        variable="center_bep_months",
        label_ko="센터 BEP 도달 기간",
        description=(
            "영상진단센터의 손익분기점(BEP) 도달 예상 기간. "
            "초기 투자비, 운영비, 검진 건수 ramp-up 속도에 따라 결정."
        ),
        recommended_range=RecommendedRange(low=18, high=36, unit="개월"),
        data_sources=[
            "알마티 센터 운영 계획",
            "유사 해외 진단센터 BEP 사례",
        ],
        last_updated="2025-03-01",
    ),
}


def get_guardrail(variable: str) -> GuardrailEntry | None:
    """Retrieve a single guardrail entry by variable name."""
    return STATIC_GUARDRAILS.get(variable)


def get_all_guardrails() -> dict[str, GuardrailEntry]:
    """Return the full guardrail registry."""
    return STATIC_GUARDRAILS
