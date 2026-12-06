"""Multi-provider Google Historical Evidence Search Adapter.

Supports:
1. Serper.dev Google Search API (`SERPER_API_KEY`)
2. Google Custom Search JSON API (`GOOGLE_CSE_API_KEY` + `GOOGLE_CSE_ID`)
3. Zero-key automatic fallback via Google News RSS Search + DuckDuckGo HTML Search
"""

from __future__ import annotations

import asyncio
import urllib.parse
from typing import Any

import feedparser
import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel

from investment_agent.config import AppSettings


class HistoricalSearchHit(BaseModel):
    """Single historical evidence search result."""

    title: str
    snippet: str
    url: str
    source: str
    published_date: str = ""
    query: str = ""


class HistoricalSearchBundle(BaseModel):
    """Aggregated historical evidence returned for an investment catalyst."""

    query: str
    provider_used: str
    hits: list[HistoricalSearchHit]


class GoogleHistoricalSearch:
    """Multi-provider Google Search engine for historical market precedents."""

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    @staticmethod
    def build_precedent_query(headline: str, affected_symbols: list[str]) -> str:
        """Transform a breaking RSS headline into a historical market evidence search query."""
        clean = " ".join(headline.split()[:11])
        syms = " ".join(affected_symbols[:3]) if affected_symbols else "S&P 500 Treasury Gold"
        return f"{clean} historical market impact precedent {syms} returns"

    async def _search_serper(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[HistoricalSearchHit]:
        resp = await client.post(
            "https://google.serper.dev/search",
            headers={
                "X-API-KEY": self.settings.serper_api_key.strip(),
                "Content-Type": "application/json",
            },
            json={"q": query, "num": max_results},
        )
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        hits: list[HistoricalSearchHit] = []
        for item in (data.get("organic") or [])[:max_results]:
            hits.append(
                HistoricalSearchHit(
                    title=str(item.get("title") or ""),
                    snippet=str(item.get("snippet") or ""),
                    url=str(item.get("link") or ""),
                    source="google_serper",
                    published_date=str(item.get("date") or ""),
                    query=query,
                )
            )
        return hits

    async def _search_google_cse(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[HistoricalSearchHit]:
        resp = await client.get(
            "https://www.googleapis.com/customsearch/v1",
            params={
                "key": self.settings.google_cse_api_key.strip(),
                "cx": self.settings.google_cse_id.strip(),
                "q": query,
                "num": min(max_results, 10),
            },
        )
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        hits: list[HistoricalSearchHit] = []
        for item in (data.get("items") or [])[:max_results]:
            hits.append(
                HistoricalSearchHit(
                    title=str(item.get("title") or ""),
                    snippet=str(item.get("snippet") or ""),
                    url=str(item.get("link") or ""),
                    source="google_cse",
                    query=query,
                )
            )
        return hits

    async def _search_google_news_rss(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[HistoricalSearchHit]:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en"
        resp = await client.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 PersonalInvestmentAgent/1.0"},
        )
        resp.raise_for_status()
        parsed = await asyncio.to_thread(feedparser.parse, resp.text)
        hits: list[HistoricalSearchHit] = []
        for entry in (parsed.entries or [])[:max_results]:
            raw_desc = str(entry.get("summary") or entry.get("description") or "")
            snippet = BeautifulSoup(raw_desc, "html.parser").get_text(" ", strip=True)
            hits.append(
                HistoricalSearchHit(
                    title=str(entry.get("title") or ""),
                    snippet=snippet[:360] or str(entry.get("title") or ""),
                    url=str(entry.get("link") or ""),
                    source="google_news_search",
                    published_date=str(entry.get("published") or ""),
                    query=query,
                )
            )
        return hits

    async def _search_ddg_html(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[HistoricalSearchHit]:
        resp = await client.post(
            "https://html.duckduckgo.com/html/",
            data={"q": query},
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"
                )
            },
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        hits: list[HistoricalSearchHit] = []
        for block in soup.select(".result")[:max_results]:
            a_tag = block.select_one(".result__a")
            snip_tag = block.select_one(".result__snippet")
            if not a_tag:
                continue
            title = a_tag.get_text(" ", strip=True)
            href = str(a_tag.get("href") or "")
            snippet = snip_tag.get_text(" ", strip=True) if snip_tag else ""
            hits.append(
                HistoricalSearchHit(
                    title=title,
                    snippet=snippet[:360],
                    url=href,
                    source="web_fallback",
                    query=query,
                )
            )
        return hits

    async def search_historical_evidence(
        self,
        query: str,
        max_results: int = 5,
    ) -> HistoricalSearchBundle:
        """Execute historical precedent search across configured providers + zero-key fallback."""
        async with httpx.AsyncClient(timeout=14.0, follow_redirects=True) as client:
            # 1. Serper.dev Google API if configured
            if self.settings.serper_api_key.strip():
                try:
                    hits = await self._search_serper(client, query, max_results)
                    if hits:
                        return HistoricalSearchBundle(
                            query=query, provider_used="serper_google", hits=hits
                        )
                except Exception:
                    pass

            # 2. Google Custom Search JSON API if configured
            if self.settings.google_cse_api_key.strip() and self.settings.google_cse_id.strip():
                try:
                    hits = await self._search_google_cse(client, query, max_results)
                    if hits:
                        return HistoricalSearchBundle(
                            query=query, provider_used="google_cse", hits=hits
                        )
                except Exception:
                    pass

            # 3. Zero-key Google News Search RSS + Web Search fallback
            combined_hits: list[HistoricalSearchHit] = []
            provider_used = "google_news_rss_fallback"
            try:
                gnews_hits = await self._search_google_news_rss(client, query, max_results)
                combined_hits.extend(gnews_hits)
            except Exception:
                pass

            if len(combined_hits) < max_results:
                try:
                    ddg_hits = await self._search_ddg_html(
                        client, query, max_results - len(combined_hits)
                    )
                    if ddg_hits:
                        provider_used = (
                            "google_news+web_fallback" if combined_hits else "web_fallback"
                        )
                        combined_hits.extend(ddg_hits)
                except Exception:
                    pass

            return HistoricalSearchBundle(
                query=query,
                provider_used=provider_used if combined_hits else "offline",
                hits=combined_hits[:max_results],
            )
