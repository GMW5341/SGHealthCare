"""DART Open API async client for SG Healthcare disclosure retrieval.

Wraps the Korean Financial Supervisory Service DART OpenAPI
(https://opendart.fss.or.kr) with rate-limit awareness and error handling.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import httpx
from pydantic import BaseModel, Field

from app.config import settings

logger = logging.getLogger(__name__)

DART_BASE_URL = "https://opendart.fss.or.kr"

# DART API rate limits: 1,000 requests/day for free tier
_MAX_RETRIES = 2
_TIMEOUT_SECONDS = 30.0


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class DartDisclosure(BaseModel):
    """Single DART disclosure list item."""

    corp_code: str = ""
    corp_name: str = ""
    stock_code: str = ""
    corp_cls: str = ""  # Y(유가), K(코스닥), N(코넥스), E(기타)
    report_nm: str = ""
    rcept_no: str = ""
    flr_nm: str = ""  # 공시 제출인
    rcept_dt: str = ""  # 접수일(YYYYMMDD)
    rm: str = ""  # 비고


class DartApiError(Exception):
    """Raised when DART API returns an error."""

    def __init__(self, status: str, message: str) -> None:
        self.status = status
        super().__init__(f"DART API error [{status}]: {message}")


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class DartClient:
    """Async client for the DART Open API.

    Usage::

        async with DartClient() as client:
            disclosures = await client.fetch_disclosure_list("20250101", "20250331")
    """

    def __init__(self, api_key: str | None = None, base_url: str = DART_BASE_URL) -> None:
        self._api_key = api_key or settings.dart_api_key
        self._base_url = base_url.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "DartClient":
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(_TIMEOUT_SECONDS),
            headers={"Accept": "application/json"},
        )
        return self

    async def __aexit__(self, *exc: Any) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError(
                "DartClient must be used as an async context manager (async with DartClient() as c: ...)"
            )
        return self._client

    # -- Internal helpers ---------------------------------------------------

    async def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send GET request with API key and basic error handling."""
        if params is None:
            params = {}
        params["crtfc_key"] = self._api_key

        for attempt in range(1, _MAX_RETRIES + 1):
            try:
                resp = await self.client.get(path, params=params)
                resp.raise_for_status()
                data = resp.json()

                # DART wraps errors in {"status": "013", "message": "..."}
                status = data.get("status", "000")
                if status not in ("000", "013"):
                    # 013 = no data (not an error per se)
                    if status == "013":
                        logger.info("DART returned no data for %s", path)
                        return data
                    raise DartApiError(status, data.get("message", "Unknown error"))

                return data

            except httpx.HTTPStatusError as exc:
                if exc.response.status_code == 429:
                    logger.warning(
                        "DART rate limit hit (attempt %d/%d)", attempt, _MAX_RETRIES
                    )
                    if attempt < _MAX_RETRIES:
                        import asyncio
                        await asyncio.sleep(2 ** attempt)
                        continue
                raise
            except httpx.TimeoutException:
                logger.warning(
                    "DART request timeout (attempt %d/%d)", attempt, _MAX_RETRIES
                )
                if attempt < _MAX_RETRIES:
                    import asyncio
                    await asyncio.sleep(1)
                    continue
                raise

        return {}  # unreachable but keeps type checker happy

    # -- Public methods -----------------------------------------------------

    async def fetch_disclosure_list(
        self,
        start_date: str,
        end_date: str,
        corp_code: str | None = None,
        page_no: int = 1,
        page_count: int = 100,
    ) -> list[dict[str, Any]]:
        """Fetch list of DART disclosures for a date range.

        Parameters
        ----------
        start_date : str
            Start date in YYYYMMDD format.
        end_date : str
            End date in YYYYMMDD format.
        corp_code : str, optional
            Corporation code. Defaults to SG Healthcare's code from config.
        page_no : int
            Page number (1-based).
        page_count : int
            Items per page (max 100).

        Returns
        -------
        list[dict]
            List of disclosure items.
        """
        params: dict[str, Any] = {
            "bgn_de": start_date,
            "end_de": end_date,
            "corp_code": corp_code or settings.sg_corp_code,
            "page_no": str(page_no),
            "page_count": str(page_count),
        }

        data = await self._get("/api/list.json", params)
        return data.get("list", [])

    async def fetch_financial_statements(
        self,
        year: int,
        quarter: int,
        corp_code: str | None = None,
        report_type: str = "OFS",
    ) -> dict[str, Any]:
        """Fetch financial statements from DART.

        Parameters
        ----------
        year : int
            Business year (e.g. 2024).
        quarter : int
            Quarter: 1, 2, 3, or 4 (4 = annual).
        corp_code : str, optional
            Corporation code. Defaults to SG Healthcare.
        report_type : str
            'OFS' (개별) or 'CFS' (연결).

        Returns
        -------
        dict
            Financial statement data including line items.
        """
        # DART report code mapping: 11013=1Q, 11012=반기, 11014=3Q, 11011=사업보고서
        reprt_code_map = {1: "11013", 2: "11012", 3: "11014", 4: "11011"}
        reprt_code = reprt_code_map.get(quarter, "11011")

        params: dict[str, Any] = {
            "corp_code": corp_code or settings.sg_corp_code,
            "bsns_year": str(year),
            "reprt_code": reprt_code,
            "fs_div": report_type,
        }

        data = await self._get("/api/fnlttSinglAcntAll.json", params)
        return data

    async def fetch_document(self, rcept_no: str) -> str:
        """Fetch the full text of a DART disclosure document.

        Parameters
        ----------
        rcept_no : str
            Receipt number of the disclosure.

        Returns
        -------
        str
            Raw document text (HTML stripped where possible).
        """
        params: dict[str, Any] = {"rcept_no": rcept_no}

        try:
            resp = await self.client.get(
                "/api/document.xml",
                params={**params, "crtfc_key": self._api_key},
            )
            resp.raise_for_status()
            # Return raw text; caller can parse XML/HTML
            return resp.text
        except Exception as e:
            logger.error("Failed to fetch document %s: %s", rcept_no, e)
            return ""

    async def fetch_peer_financials(
        self,
        corp_codes: list[str],
        year: int | None = None,
        quarter: int = 4,
    ) -> list[dict[str, Any]]:
        """Fetch financial statements for multiple peer companies.

        Parameters
        ----------
        corp_codes : list[str]
            List of DART corporation codes for peer companies.
        year : int, optional
            Business year. Defaults to current year - 1.
        quarter : int
            Quarter (default 4 = annual report).

        Returns
        -------
        list[dict]
            List of financial statement data, one per corp_code.
        """
        if year is None:
            from datetime import datetime
            year = datetime.now().year - 1

        results: list[dict[str, Any]] = []
        for code in corp_codes:
            try:
                data = await self.fetch_financial_statements(
                    year=year,
                    quarter=quarter,
                    corp_code=code,
                )
                data["_corp_code"] = code
                results.append(data)
            except Exception as e:
                logger.warning("Failed to fetch financials for %s: %s", code, e)
                results.append({"_corp_code": code, "error": str(e)})

        return results
