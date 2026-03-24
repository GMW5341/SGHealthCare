"""3-tier domain parsing for SG Healthcare DART disclosures.

Tier 1: Keyword matching for product/region/event classification.
Tier 2: Regex extraction for amount, quantity, counterparty, delivery date.
Tier 3: LLM fallback (delegates to guardrail_dynamic).

All monetary values normalized to 백만원 (millions of KRW).
"""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------


class DomainParseResult(BaseModel):
    """Structured extraction result from a DART disclosure."""

    product_type: Optional[str] = Field(
        None, description="MRI | CT | XRAY | ULTRASOUND | DENTAL | AI_SW | CENTER | UNKNOWN"
    )
    region: Optional[str] = Field(
        None,
        description="CENTRAL_ASIA | SOUTHEAST_ASIA | NORTH_AMERICA | EUROPE | KOREA | CIS | MIDDLE_EAST | UNKNOWN",
    )
    event_type: Optional[str] = Field(
        None, description="CONTRACT | FDA | CENTER | INVESTMENT | PARTNERSHIP | FINANCIAL | UNKNOWN"
    )
    amount: Optional[float] = Field(None, description="금액 (백만원)")
    quantity: Optional[int] = Field(None, description="수량 (대/세트)")
    counterparty: Optional[str] = Field(None, description="계약 상대방")
    delivery_date: Optional[date] = Field(None, description="납품/이행 예정일")
    confidence: float = Field(0.0, ge=0, le=1, description="파싱 신뢰도")
    tier_used: int = Field(1, description="사용된 파싱 티어 (1/2/3)")


# ---------------------------------------------------------------------------
# Tier 1: Keyword dictionaries
# ---------------------------------------------------------------------------

# Product type keywords
_PRODUCT_KEYWORDS: dict[str, list[str]] = {
    "MRI": [
        "MRI", "mri", "자기공명", "INVICTUS", "1.5T", "1.5t",
        "3.0T", "3.0t", "자기공명영상", "MR장비",
    ],
    "CT": [
        "CT", "ct", "컴퓨터단층", "CereTom", "전산화단층", "씨티",
    ],
    "XRAY": [
        "X-ray", "x-ray", "X-RAY", "엑스레이", "DR", "디지털방사선",
        "촬영장치", "방사선", "X선",
    ],
    "ULTRASOUND": [
        "초음파", "ultrasound", "ULTRASOUND", "소노", "에코",
    ],
    "DENTAL": [
        "치과", "dental", "DENTAL", "파노라마", "CBCT", "구강",
    ],
    "AI_SW": [
        "AI", "인공지능", "딥러닝", "SwanVision", "소프트웨어", "SW",
        "알고리즘", "영상판독", "CAD", "자동판독", "IAI",
    ],
    "CENTER": [
        "센터", "center", "진단센터", "영상센터", "검진센터",
        "메디컬센터", "클리닉",
    ],
}

# Region keywords
_REGION_KEYWORDS: dict[str, list[str]] = {
    "CENTRAL_ASIA": [
        "우즈베키스탄", "카자흐스탄", "키르기스스탄", "타지키스탄", "투르크메니스탄",
        "중앙아시아", "타슈켄트", "알마티", "비슈케크", "CIS", "독립국가연합",
    ],
    "SOUTHEAST_ASIA": [
        "베트남", "인도네시아", "필리핀", "태국", "말레이시아", "미얀마",
        "캄보디아", "라오스", "동남아", "아세안", "ASEAN",
    ],
    "NORTH_AMERICA": [
        "미국", "USA", "US", "캐나다", "북미", "FDA",
    ],
    "EUROPE": [
        "유럽", "독일", "프랑스", "영국", "이탈리아", "스페인",
        "EU", "CE", "CE인증",
    ],
    "KOREA": [
        "국내", "한국", "서울", "부산", "대구", "인천", "광주",
        "대전", "울산", "세종", "경기",
    ],
    "CIS": [
        "러시아", "벨라루스", "아르메니아", "아제르바이잔", "몰도바",
        "조지아", "우크라이나",
    ],
    "MIDDLE_EAST": [
        "중동", "사우디", "UAE", "두바이", "카타르", "쿠웨이트",
        "오만", "바레인", "이란", "이라크",
    ],
}

# Event type keywords
_EVENT_KEYWORDS: dict[str, list[str]] = {
    "CONTRACT": [
        "공급계약", "판매계약", "납품", "수주", "계약체결",
        "단일판매", "단일공급", "수출계약",
    ],
    "FDA": [
        "FDA", "510(k)", "510k", "인허가", "허가", "승인",
        "De Novo", "PMA", "규제승인",
    ],
    "CENTER": [
        "센터 개소", "센터 설립", "센터 오픈", "진단센터",
        "합작", "JV", "조인트벤처",
    ],
    "INVESTMENT": [
        "투자", "증자", "출자", "자금조달", "유상증자",
        "전환사채", "CB", "BW", "신주인수권",
    ],
    "PARTNERSHIP": [
        "MOU", "양해각서", "업무협약", "제휴", "파트너십",
        "협력", "기술이전", "라이선스",
    ],
    "FINANCIAL": [
        "사업보고서", "분기보고서", "반기보고서", "감사보고서",
        "실적", "매출", "영업이익", "결산",
    ],
}


# ---------------------------------------------------------------------------
# Tier 2: Regex patterns
# ---------------------------------------------------------------------------

# Amount patterns (Korean won)
_AMOUNT_PATTERNS: list[tuple[re.Pattern[str], float]] = [
    # 1,234억원 or 1234억원 → multiply by 10,000 (억 → 백만)
    (re.compile(r"([\d,]+(?:\.\d+)?)\s*억\s*원"), 10_000.0),
    # 1,234백만원 or 1234백만원 → already in 백만원
    (re.compile(r"([\d,]+(?:\.\d+)?)\s*백만\s*원"), 1.0),
    # 1,234,000,000원 (full won) → divide by 1,000,000
    (re.compile(r"([\d,]+)\s*원(?!\s*[/달])"), 0.000001),
    # USD patterns: USD 1,234,000 or $1,234,000
    (re.compile(r"(?:USD|US\$|\$)\s*([\d,]+(?:\.\d+)?)"), None),  # needs FX conversion
    # 1,234천원 → divide by 1,000
    (re.compile(r"([\d,]+(?:\.\d+)?)\s*천\s*원"), 0.001),
]

# Quantity patterns
_QUANTITY_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(\d+)\s*대"),
    re.compile(r"(\d+)\s*세트"),
    re.compile(r"(\d+)\s*식"),
    re.compile(r"(\d+)\s*기"),
    re.compile(r"(\d+)\s*unit", re.IGNORECASE),
]

# Date patterns
_DATE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # 2025년 3월 15일
    (re.compile(r"(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일"), "%Y-%m-%d"),
    # 2025.03.15 or 2025-03-15
    (re.compile(r"(\d{4})[.\-/](\d{1,2})[.\-/](\d{1,2})"), "%Y-%m-%d"),
    # 25년 3월 or 2025년 3월 (no day)
    (re.compile(r"(\d{2,4})\s*년\s*(\d{1,2})\s*월"), "%Y-%m"),
]

# Counterparty pattern: look for quoted names or specific patterns
_COUNTERPARTY_PATTERNS: list[re.Pattern[str]] = [
    # "Company Name" or 「Company Name」
    re.compile(r"[\"「『](.*?)[\"」』]"),
    # 계약상대방: Company Name or 상대방: Company Name
    re.compile(r"(?:계약\s*)?상대[방자방]\s*[:：]\s*(.+?)(?:\s*[,\n(]|$)"),
    # 매수인: or 매도인: or 수요자:
    re.compile(r"(?:매수인|매도인|수요자|발주처|거래처)\s*[:：]\s*(.+?)(?:\s*[,\n(]|$)"),
]

# USD to KRW approximate rate (for rough conversion)
_USD_TO_KRW_APPROX = 1350.0  # 백만원 conversion: USD * rate / 1_000_000


# ---------------------------------------------------------------------------
# Tier 1: Keyword matching
# ---------------------------------------------------------------------------


def _match_keywords(
    text: str, keyword_dict: dict[str, list[str]]
) -> tuple[str | None, float]:
    """Find the best matching category by counting keyword hits.

    Returns (category, confidence) where confidence ∈ [0, 1].
    """
    scores: dict[str, int] = {}
    text_lower = text.lower()

    for category, keywords in keyword_dict.items():
        count = sum(1 for kw in keywords if kw.lower() in text_lower)
        if count > 0:
            scores[category] = count

    if not scores:
        return None, 0.0

    best = max(scores, key=scores.get)  # type: ignore[arg-type]
    # Confidence: more keyword hits → higher confidence, capped at 1.0
    max_possible = max(len(v) for v in keyword_dict.values())
    confidence = min(scores[best] / max(max_possible * 0.3, 1), 1.0)
    return best, round(confidence, 2)


def _tier1_classify(title: str, content: str) -> dict[str, tuple[str | None, float]]:
    """Tier 1: keyword-based classification for product, region, event."""
    combined = f"{title} {content}"

    product, p_conf = _match_keywords(combined, _PRODUCT_KEYWORDS)
    region, r_conf = _match_keywords(combined, _REGION_KEYWORDS)
    event, e_conf = _match_keywords(combined, _EVENT_KEYWORDS)

    return {
        "product_type": (product, p_conf),
        "region": (region, r_conf),
        "event_type": (event, e_conf),
    }


# ---------------------------------------------------------------------------
# Tier 2: Regex extraction
# ---------------------------------------------------------------------------


def _extract_amount(text: str) -> float | None:
    """Extract the first monetary amount and normalize to 백만원."""
    for pattern, multiplier in _AMOUNT_PATTERNS:
        match = pattern.search(text)
        if match:
            raw = match.group(1).replace(",", "")
            value = float(raw)
            if multiplier is None:
                # USD → approximate KRW 백만원
                return round(value * _USD_TO_KRW_APPROX / 1_000_000, 2)
            return round(value * multiplier, 2)
    return None


def _extract_quantity(text: str) -> int | None:
    """Extract the first quantity (대/세트/식/기)."""
    for pattern in _QUANTITY_PATTERNS:
        match = pattern.search(text)
        if match:
            return int(match.group(1))
    return None


def _extract_delivery_date(text: str) -> date | None:
    """Extract the first date-like pattern and parse to date."""
    for pattern, fmt in _DATE_PATTERNS:
        match = pattern.search(text)
        if match:
            groups = match.groups()
            try:
                year = int(groups[0])
                if year < 100:
                    year += 2000
                month = int(groups[1])
                day = int(groups[2]) if len(groups) > 2 else 1
                return date(year, month, day)
            except (ValueError, IndexError):
                continue
    return None


def _extract_counterparty(text: str) -> str | None:
    """Extract counterparty name from the text."""
    for pattern in _COUNTERPARTY_PATTERNS:
        match = pattern.search(text)
        if match:
            name = match.group(1).strip()
            if len(name) >= 2:  # filter out noise
                return name
    return None


def _tier2_extract(title: str, content: str) -> dict[str, Any]:
    """Tier 2: regex-based extraction for structured fields."""
    combined = f"{title}\n{content}"

    return {
        "amount": _extract_amount(combined),
        "quantity": _extract_quantity(combined),
        "counterparty": _extract_counterparty(combined),
        "delivery_date": _extract_delivery_date(combined),
    }


# ---------------------------------------------------------------------------
# Tier 3: LLM fallback (stub)
# ---------------------------------------------------------------------------


async def _tier3_llm_fallback(
    title: str,
    content: str,
    partial_result: DomainParseResult,
) -> DomainParseResult:
    """Tier 3: LLM-based extraction for fields that Tier 1+2 could not resolve.

    Currently a stub. In production, this delegates to guardrail_dynamic
    or a dedicated extraction prompt.
    """
    try:
        from app.services.guardrail_dynamic import ask_guardrail

        # Only call LLM if critical fields are missing
        missing_fields = []
        if partial_result.product_type is None:
            missing_fields.append("product_type")
        if partial_result.event_type is None:
            missing_fields.append("event_type")

        if not missing_fields:
            return partial_result

        question = (
            f"다음 DART 공시의 {', '.join(missing_fields)} 을/를 판별해주세요.\n"
            f"제목: {title}\n"
            f"내용 (앞 500자): {content[:500]}"
        )

        response = await ask_guardrail(
            variable="disclosure_classification",
            question=question,
            context={"title": title, "content_preview": content[:500]},
        )

        # The guardrail response isn't structured for this use case,
        # so we just log it and return the partial result.
        logger.info("Tier 3 LLM response received (mock or real)")

    except Exception as e:
        logger.debug("Tier 3 LLM fallback failed: %s", e)

    partial_result.tier_used = 3
    return partial_result


# ---------------------------------------------------------------------------
# Type import for tier2 return
# ---------------------------------------------------------------------------
from typing import Any


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


async def parse_disclosure(title: str, content: str) -> DomainParseResult:
    """Parse a DART disclosure using the 3-tier pipeline.

    Tier 1: Keyword matching for classification (product, region, event).
    Tier 2: Regex extraction for structured data (amount, quantity, date, counterparty).
    Tier 3: LLM fallback for unresolved fields.

    Parameters
    ----------
    title : str
        Disclosure title (공시 제목).
    content : str
        Disclosure body text (공시 본문).

    Returns
    -------
    DomainParseResult
        Structured extraction with classification, amounts, and confidence.
    """
    # -- Tier 1: Classification --
    classifications = _tier1_classify(title, content)

    product_type, p_conf = classifications["product_type"]
    region, r_conf = classifications["region"]
    event_type, e_conf = classifications["event_type"]

    # -- Tier 2: Extraction --
    extractions = _tier2_extract(title, content)

    # Compute overall confidence
    conf_values = [c for c in [p_conf, r_conf, e_conf] if c > 0]
    overall_confidence = round(sum(conf_values) / len(conf_values), 2) if conf_values else 0.0

    # Boost confidence if Tier 2 found structured data
    if extractions["amount"] is not None:
        overall_confidence = min(overall_confidence + 0.1, 1.0)
    if extractions["quantity"] is not None:
        overall_confidence = min(overall_confidence + 0.05, 1.0)

    result = DomainParseResult(
        product_type=product_type,
        region=region,
        event_type=event_type,
        amount=extractions["amount"],
        quantity=extractions["quantity"],
        counterparty=extractions["counterparty"],
        delivery_date=extractions["delivery_date"],
        confidence=round(overall_confidence, 2),
        tier_used=2 if any(v is not None for v in extractions.values()) else 1,
    )

    # -- Tier 3: LLM fallback if critical fields missing --
    if result.product_type is None or result.event_type is None:
        result = await _tier3_llm_fallback(title, content, result)

    return result
