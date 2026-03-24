"""Dynamic guardrail using Claude API with caching and usage tracking.

Provides LLM-backed contextual guidance for simulation variables,
enforcing the 4 guardrail principles from the PRD.
"""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.config import settings

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------


class EvidenceItem(BaseModel):
    source: str = Field(..., description="출처 (e.g. 'DART 2024 사업보고서')")
    excerpt: str = Field(..., description="관련 내용 발췌")
    relevance: float = Field(0.0, ge=0, le=1, description="관련도 점수")


class GuardrailResponse(BaseModel):
    variable: str
    question: str
    recommended_range: dict[str, float] = Field(
        ..., description="{'low': float, 'high': float}"
    )
    evidences: list[EvidenceItem] = Field(default_factory=list)
    uncertainty: str = Field(
        ...,
        description="불확실성 수준: 'low' | 'medium' | 'high'",
    )
    next_action: str = Field(
        "",
        description="사용자에게 권장하는 다음 단계",
    )
    is_cached: bool = False
    is_mock: bool = False


# ---------------------------------------------------------------------------
# System prompt enforcing the 4 guardrail principles
# ---------------------------------------------------------------------------

GUARDRAIL_SYSTEM_PROMPT = """\
당신은 에스지헬스케어(SG Healthcare) 기업 분석 전문 AI 어시스턴트입니다.
시뮬레이션 변수에 대한 가이드라인을 제공할 때 다음 4가지 원칙을 반드시 준수하세요:

1. 근거 투명성: 모든 추천 범위와 의견에는 반드시 출처와 근거를 명시합니다.
   - DART 공시, 사업보고서, IR 자료, 시장 보고서 등 구체적 출처를 제시합니다.
   - 출처가 불분명한 경우 이를 명시합니다.

2. 범위 제시: 단일 값이 아닌 범위(low~high)를 제시합니다.
   - Bull/Base/Bear 시나리오별 범위를 고려합니다.
   - 범위의 근거를 설명합니다.

3. 불확실성 정직: 불확실성의 수준과 원인을 솔직하게 인정합니다.
   - 데이터 부족, 시장 변동성, 규제 불확실성 등을 명시합니다.
   - 확신도를 'low', 'medium', 'high'로 표현합니다.

4. 확신 금지: 절대적 확신이나 단정적 표현을 사용하지 않습니다.
   - "반드시", "확실히", "틀림없이" 등의 표현을 사용하지 않습니다.
   - "~로 추정됩니다", "~일 가능성이 높습니다" 등 유보적 표현을 사용합니다.

응답은 반드시 아래 JSON 형식으로 제공하세요:
{
  "recommended_range": {"low": <number>, "high": <number>},
  "evidences": [
    {"source": "<출처>", "excerpt": "<발췌 내용>", "relevance": <0~1>}
  ],
  "uncertainty": "low|medium|high",
  "next_action": "<사용자에게 권장하는 다음 단계>"
}
"""


# ---------------------------------------------------------------------------
# In-memory cache (fallback when Redis is unavailable)
# ---------------------------------------------------------------------------

_memory_cache: dict[str, tuple[GuardrailResponse, datetime]] = {}
_monthly_usage_count: int = 0
_usage_month: str = ""


def _cache_key(question: str) -> str:
    """Create a deterministic cache key from the question text."""
    return hashlib.sha256(question.encode("utf-8")).hexdigest()


def _get_from_memory_cache(key: str) -> GuardrailResponse | None:
    """Check in-memory cache (used when Redis is unavailable)."""
    entry = _memory_cache.get(key)
    if entry is None:
        return None
    response, expires_at = entry
    if datetime.utcnow() > expires_at:
        del _memory_cache[key]
        return None
    cached = response.model_copy()
    cached.is_cached = True
    return cached


def _set_memory_cache(key: str, response: GuardrailResponse, ttl: int) -> None:
    """Store in in-memory cache."""
    _memory_cache[key] = (response, datetime.utcnow() + timedelta(seconds=ttl))


def _track_usage() -> int:
    """Increment and return monthly LLM call count."""
    global _monthly_usage_count, _usage_month
    current_month = datetime.utcnow().strftime("%Y-%m")
    if current_month != _usage_month:
        _usage_month = current_month
        _monthly_usage_count = 0
    _monthly_usage_count += 1
    return _monthly_usage_count


# ---------------------------------------------------------------------------
# Redis helpers
# ---------------------------------------------------------------------------


async def _get_from_redis(key: str) -> GuardrailResponse | None:
    """Try to fetch a cached response from Redis."""
    try:
        import redis.asyncio as aioredis

        r = aioredis.from_url(settings.redis_url, decode_responses=True)
        raw = await r.get(f"guardrail:{key}")
        await r.aclose()
        if raw is None:
            return None
        data = json.loads(raw)
        resp = GuardrailResponse(**data)
        resp.is_cached = True
        return resp
    except Exception:
        logger.debug("Redis unavailable for guardrail cache read")
        return None


async def _set_redis(key: str, response: GuardrailResponse, ttl: int) -> None:
    """Store response in Redis with TTL."""
    try:
        import redis.asyncio as aioredis

        r = aioredis.from_url(settings.redis_url, decode_responses=True)
        await r.setex(
            f"guardrail:{key}",
            ttl,
            response.model_dump_json(),
        )
        await r.aclose()
    except Exception:
        logger.debug("Redis unavailable for guardrail cache write")


# ---------------------------------------------------------------------------
# Mock response (used when no API key is configured)
# ---------------------------------------------------------------------------


def _build_mock_response(variable: str, question: str) -> GuardrailResponse:
    """Return a plausible mock response for development/testing."""
    from app.services.guardrail_static import get_guardrail

    entry = get_guardrail(variable)
    if entry:
        low = entry.recommended_range.low
        high = entry.recommended_range.high
        sources = entry.data_sources
        desc = entry.description
    else:
        low, high = 0.0, 100.0
        sources = ["기본값"]
        desc = f"'{variable}' 변수에 대한 가이드라인"

    return GuardrailResponse(
        variable=variable,
        question=question,
        recommended_range={"low": low, "high": high},
        evidences=[
            EvidenceItem(
                source=sources[0] if sources else "N/A",
                excerpt=desc,
                relevance=0.7,
            )
        ],
        uncertainty="medium",
        next_action=(
            "이 범위는 과거 데이터 기반 추정치입니다. "
            "최신 DART 공시 및 IR 자료를 확인하여 가정을 업데이트하시기 바랍니다."
        ),
        is_mock=True,
    )


# ---------------------------------------------------------------------------
# Claude API call
# ---------------------------------------------------------------------------


async def _call_claude(
    variable: str,
    question: str,
    context: dict[str, Any],
) -> GuardrailResponse:
    """Call Claude Sonnet API with JSON mode to get guardrail guidance."""
    try:
        import anthropic
    except ImportError:
        logger.warning("anthropic package not installed; returning mock response")
        return _build_mock_response(variable, question)

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    # Build user message with context
    context_text = ""
    if context:
        if "dart_summary" in context:
            context_text += f"\n[DART 데이터 요약]\n{context['dart_summary']}\n"
        if "kb_chunks" in context:
            context_text += "\n[Knowledge Base 참고 자료]\n"
            for chunk in context["kb_chunks"]:
                context_text += f"- {chunk}\n"
        if "current_value" in context:
            context_text += f"\n[현재 설정값] {context['current_value']}\n"

    user_message = (
        f"변수: {variable}\n"
        f"질문: {question}\n"
        f"{context_text}\n"
        f"위 변수에 대해 추천 범위, 근거, 불확실성 수준을 JSON으로 응답해주세요."
    )

    try:
        response = await client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=GUARDRAIL_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        # Parse the response text as JSON
        raw_text = response.content[0].text
        # Try to extract JSON from the response
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError:
            # Try to find JSON block in the response
            import re

            json_match = re.search(r"\{[\s\S]*\}", raw_text)
            if json_match:
                data = json.loads(json_match.group())
            else:
                logger.error("Failed to parse Claude response as JSON")
                return _build_mock_response(variable, question)

        return GuardrailResponse(
            variable=variable,
            question=question,
            recommended_range=data.get("recommended_range", {"low": 0, "high": 100}),
            evidences=[
                EvidenceItem(**ev) for ev in data.get("evidences", [])
            ],
            uncertainty=data.get("uncertainty", "medium"),
            next_action=data.get("next_action", ""),
        )
    except Exception as e:
        logger.error("Claude API call failed: %s", e)
        return _build_mock_response(variable, question)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


async def ask_guardrail(
    variable: str,
    question: str,
    context: dict[str, Any] | None = None,
) -> GuardrailResponse:
    """Get dynamic guardrail guidance for a simulation variable.

    1. Check Redis cache (hash of question).
    2. If cache miss and API key configured, call Claude Sonnet.
    3. If no API key, return mock response.
    4. Cache result with 24h TTL.
    5. Track monthly usage count.

    Parameters
    ----------
    variable:
        The simulation variable name (e.g. 'fda_probability').
    question:
        The user's natural-language question about this variable.
    context:
        Optional dict with 'dart_summary', 'kb_chunks', 'current_value', etc.

    Returns
    -------
    GuardrailResponse with recommended range, evidences, and uncertainty.
    """
    if context is None:
        context = {}

    cache_key = _cache_key(question)
    ttl = settings.guardrail_cache_ttl

    # 1. Check Redis cache
    cached = await _get_from_redis(cache_key)
    if cached is not None:
        return cached

    # 1b. Check in-memory fallback cache
    cached = _get_from_memory_cache(cache_key)
    if cached is not None:
        return cached

    # 2. Check if API key is configured
    if not settings.anthropic_api_key:
        logger.info("No Anthropic API key configured; returning mock guardrail response")
        response = _build_mock_response(variable, question)
    else:
        # Check monthly usage cap
        usage = _track_usage()
        if usage > settings.llm_monthly_cap:
            logger.warning(
                "Monthly LLM usage cap reached (%d/%d); returning mock",
                usage,
                settings.llm_monthly_cap,
            )
            response = _build_mock_response(variable, question)
        else:
            response = await _call_claude(variable, question, context)

    # 3. Cache the response
    await _set_redis(cache_key, response, ttl)
    _set_memory_cache(cache_key, response, ttl)

    return response


def get_monthly_usage() -> int:
    """Return the current month's LLM call count."""
    current_month = datetime.utcnow().strftime("%Y-%m")
    if current_month != _usage_month:
        return 0
    return _monthly_usage_count
