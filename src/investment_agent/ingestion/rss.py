"""Priority #1 RSS Flow Ingestion & Portfolio Impact Pre-Screening Engine."""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any

import feedparser
import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

from investment_agent.db import StateDatabase, utc_now_iso


class RSSItemRecord(BaseModel):
    """Normalized RSS feed item with portfolio impact assessment."""

    id: int | None = None
    guid_hash: str
    feed_name: str
    category: str
    title: str
    summary: str
    link: str
    published_at: str
    ingested_at: str
    impact_score: float = Field(default=0.0, ge=0.0, le=1.0)
    impact_direction: str = "neutral"
    affected_symbols: list[str] = Field(default_factory=list)
    urgency: str = "monitor"
    impact_rationale: str = ""
    analyzed: bool = False


MACRO_CATALYST_RULES: list[dict[str, Any]] = [
    {
        "keywords": [
            "federal reserve", "fomc", "rate cut", "rate hike", "powell", "monetary policy",
            "interest rate", "ecb", "bce", "lagarde", "banque centrale", "baisse des taux", "hausse des taux",
        ],
        "asset_classes": ["bonds_cash", "stocks_etfs", "commodities", "forex_macro"],
        "weight": 0.42,
        "label": "Central bank interest rate decision (ECB / Fed)",
    },
    {
        "keywords": ["cpi", "inflation", "pce", "stagflation", "consumer prices", "prix à la consommation", "pouvoir d'achat"],
        "asset_classes": ["commodities", "bonds_cash", "stocks_etfs"],
        "weight": 0.38,
        "label": "Inflation & cost-of-living news",
    },
    {
        "keywords": ["treasury yield", "10-year yield", "yield curve", "oat", "bund", "obligations", "sovereign debt"],
        "asset_classes": ["bonds_cash", "stocks_etfs"],
        "weight": 0.34,
        "label": "Government bond & interest yield shift",
    },
    {
        "keywords": ["gold", "bullion", "precious metal", "safe haven", "l'or", "cours de l'or", "valeur refuge"],
        "asset_classes": ["commodities"],
        "weight": 0.35,
        "label": "Gold & safe-haven demand",
    },
    {
        "keywords": ["opec", "crude oil", "brent", "wti", "energy supply", "pétrole", "matières premières", "commodity"],
        "asset_classes": ["commodities", "stocks_etfs"],
        "weight": 0.35,
        "label": "Energy & raw materials news",
    },
    {
        "keywords": ["recession", "récession", "nonfarm payrolls", "unemployment", "chômage", "gdp", "pib", "pmi"],
        "asset_classes": ["stocks_etfs", "bonds_cash"],
        "weight": 0.34,
        "label": "Economic growth & jobs news",
    },
    {
        "keywords": ["dollar", "dxy", "forex", "currency", "tariff", "droits de douane", "euro", "eur/usd"],
        "asset_classes": ["forex_macro", "commodities", "stocks_etfs"],
        "weight": 0.30,
        "label": "Euro / Dollar & trade news",
    },
    {
        "keywords": ["s&p 500", "nasdaq", "cac 40", "msci world", "earnings", "résultats", "bourse", "actions", "pea"],
        "asset_classes": ["stocks_etfs"],
        "weight": 0.28,
        "label": "Stock market & company earnings news",
    },
]

BULLISH_CUES = {
    "rally", "surge", "beat", "easing", "rate cut", "soft landing", "rebound",
    "stimulus", "breakout", "inflows", "upgrade", "disinflation", "expansion",
}
BEARISH_CUES = {
    "plunge", "selloff", "hawkish", "rate hike", "recession", "default", "miss",
    "downgrade", "stagflation", "tariff", "escalation", "embargo", "inflation spike",
    "slump", "crisis", "warning",
}


def strip_html(raw: str) -> str:
    if not raw:
        return ""
    soup = BeautifulSoup(raw, "html.parser")
    text = soup.get_text(" ", strip=True)
    return re.sub(r"\s+", " ", text).strip()[:1200]


def estimate_portfolio_impact(
    title: str,
    summary: str,
    feed_category: str,
    holdings: list[dict[str, Any]],
) -> dict[str, Any]:
    """Fast deterministic impact pre-scorer linking RSS headlines to current holdings."""
    blob = f"{title} {summary}".lower()
    matched_symbols: list[str] = []
    reasons: list[str] = []
    score = 0.12

    # 1. Direct symbol or fund-name mention against current portfolio
    for h in holdings:
        sym = str(h.get("symbol", "")).upper()
        if not sym:
            continue
        sym_pattern = rf"\b{re.escape(sym.lower())}\b"
        if re.search(sym_pattern, blob):
            matched_symbols.append(sym)
            score += 0.35
            reasons.append(f"Directly mentions portfolio holding {sym}")

    # 2. Macro & asset-class linkage rules
    holdings_by_class: dict[str, list[str]] = {}
    for h in holdings:
        ac = str(h.get("asset_class", "stocks_etfs"))
        holdings_by_class.setdefault(ac, []).append(str(h.get("symbol", "")))

    for rule in MACRO_CATALYST_RULES:
        hits = [kw for kw in rule["keywords"] if kw in blob]
        if hits:
            score += rule["weight"] * min(1.0 + 0.15 * (len(hits) - 1), 1.35)
            reasons.append(f"{rule['label']} ({', '.join(hits[:2])})")
            for ac in rule["asset_classes"]:
                for sym in holdings_by_class.get(ac, []):
                    if sym not in matched_symbols:
                        matched_symbols.append(sym)

    # Category baseline alignment
    if feed_category in holdings_by_class and not matched_symbols:
        matched_symbols.extend(holdings_by_class[feed_category][:2])
        score += 0.08

    score = round(min(max(score, 0.05), 0.95), 2)

    bull_hits = sum(1 for cue in BULLISH_CUES if cue in blob)
    bear_hits = sum(1 for cue in BEARISH_CUES if cue in blob)
    if bull_hits > bear_hits and bull_hits > 0:
        direction = "bullish"
    elif bear_hits > bull_hits and bear_hits > 0:
        direction = "bearish"
    elif bull_hits > 0 and bear_hits > 0:
        direction = "mixed"
    else:
        direction = "neutral"

    if score >= 0.72:
        urgency = "immediate"
    elif score >= 0.48:
        urgency = "short_term"
    else:
        urgency = "monitor"

    rationale = "; ".join(reasons[:3]) if reasons else "General market background monitoring"
    return {
        "impact_score": score,
        "impact_direction": direction,
        "affected_symbols": matched_symbols[:6],
        "urgency": urgency,
        "impact_rationale": rationale,
    }


class RSSIngestor:
    """Fetches, deduplicates, and scores financial RSS streams against the portfolio."""

    def __init__(self, db: StateDatabase) -> None:
        self.db = db

    def list_feeds(self, enabled_only: bool = False) -> list[dict[str, Any]]:
        query = "SELECT * FROM rss_feeds"
        if enabled_only:
            query += " WHERE enabled = 1"
        query += " ORDER BY priority DESC, id ASC"
        with self.db.connect() as conn:
            rows = conn.execute(query).fetchall()
            return [dict(r) for r in rows]

    def add_feed(
        self,
        name: str,
        url: str,
        category: str = "stocks_etfs",
        priority: int = 7,
    ) -> dict[str, Any]:
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO rss_feeds (name, url, category, priority, enabled)
                VALUES (?, ?, ?, ?, 1)
                ON CONFLICT(url) DO UPDATE SET
                    name = excluded.name,
                    category = excluded.category,
                    priority = excluded.priority,
                    enabled = 1
                """,
                (name.strip(), url.strip(), category, priority),
            )
            row = conn.execute(
                "SELECT * FROM rss_feeds WHERE url = ?", (url.strip(),)
            ).fetchone()
            return dict(row) if row else {"id": cur.lastrowid, "name": name, "url": url}

    def delete_feed(self, feed_id: int) -> None:
        with self.db.connect() as conn:
            conn.execute("DELETE FROM rss_feeds WHERE id = ?", (feed_id,))

    def _get_holdings(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM holdings").fetchall()]

    async def _fetch_single_feed(
        self,
        client: httpx.AsyncClient,
        feed: dict[str, Any],
    ) -> tuple[dict[str, Any], list[dict[str, Any]], str | None]:
        try:
            resp = await client.get(
                feed["url"],
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "PersonalInvestmentAgent/1.0 (+RSS)"
                    ),
                    "Accept": "application/rss+xml, application/xml, text/xml, */*",
                },
            )
            resp.raise_for_status()
            parsed = await asyncio.to_thread(feedparser.parse, resp.text)
            entries = list(parsed.entries or [])[:20]
            return feed, entries, None
        except Exception as exc:
            return feed, [], str(exc)[:300]

    async def poll_all_feeds(self, max_per_feed: int = 15) -> dict[str, Any]:
        """Fetch all enabled RSS feeds concurrently, score impact, and persist new items."""
        feeds = self.list_feeds(enabled_only=True)
        holdings = self._get_holdings()
        now = utc_now_iso()

        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            results = await asyncio.gather(
                *(self._fetch_single_feed(client, f) for f in feeds)
            )

        inserted = 0
        errors: list[dict[str, str]] = []

        with self.db.connect() as conn:
            for feed, entries, err in results:
                conn.execute(
                    "UPDATE rss_feeds SET last_fetched_at = ?, last_error = ? WHERE id = ?",
                    (now, err, feed["id"]),
                )
                if err:
                    errors.append({"feed": feed["name"], "error": err})
                    continue

                for entry in entries[:max_per_feed]:
                    title = strip_html(str(entry.get("title") or "")).strip()
                    if not title:
                        continue
                    link = str(entry.get("link") or "").strip()
                    raw_summary = str(
                        entry.get("summary") or entry.get("description") or ""
                    )
                    summary = strip_html(raw_summary)
                    published = str(
                        entry.get("published")
                        or entry.get("updated")
                        or now
                    )
                    uid_basis = f"{link or entry.get('id') or ''}::{title.lower()}"
                    guid_hash = hashlib.sha256(uid_basis.encode("utf-8")).hexdigest()[:32]

                    impact = estimate_portfolio_impact(
                        title=title,
                        summary=summary,
                        feed_category=feed["category"],
                        holdings=holdings,
                    )

                    cur = conn.execute(
                        """
                        INSERT OR IGNORE INTO rss_items (
                            guid_hash, feed_name, category, title, summary, link,
                            published_at, ingested_at, impact_score, impact_direction,
                            affected_symbols_json, urgency, impact_rationale, analyzed
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                        """,
                        (
                            guid_hash,
                            feed["name"],
                            feed["category"],
                            title,
                            summary,
                            link,
                            published,
                            now,
                            impact["impact_score"],
                            impact["impact_direction"],
                            json.dumps(impact["affected_symbols"]),
                            impact["urgency"],
                            impact["impact_rationale"],
                        ),
                    )
                    if cur.rowcount and cur.rowcount > 0:
                        inserted += 1

        return {
            "feeds_polled": len(feeds),
            "new_items_inserted": inserted,
            "errors": errors,
            "polled_at": now,
        }

    def inject_custom_item(
        self,
        title: str,
        summary: str,
        category: str = "stocks_etfs",
        feed_name: str = "Manual Market Catalyst",
        link: str = "",
    ) -> RSSItemRecord:
        """Insert a custom or simulated RSS catalyst event and score its portfolio impact."""
        holdings = self._get_holdings()
        now = utc_now_iso()
        guid_hash = hashlib.sha256(f"{title}::{now}".encode("utf-8")).hexdigest()[:32]
        impact = estimate_portfolio_impact(title, summary, category, holdings)

        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO rss_items (
                    guid_hash, feed_name, category, title, summary, link,
                    published_at, ingested_at, impact_score, impact_direction,
                    affected_symbols_json, urgency, impact_rationale, analyzed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    guid_hash,
                    feed_name,
                    category,
                    title.strip(),
                    summary.strip(),
                    link.strip(),
                    now,
                    now,
                    impact["impact_score"],
                    impact["impact_direction"],
                    json.dumps(impact["affected_symbols"]),
                    impact["urgency"],
                    impact["impact_rationale"],
                ),
            )
            item_id = cur.lastrowid

        return RSSItemRecord(
            id=item_id,
            guid_hash=guid_hash,
            feed_name=feed_name,
            category=category,
            title=title.strip(),
            summary=summary.strip(),
            link=link.strip(),
            published_at=now,
            ingested_at=now,
            impact_score=impact["impact_score"],
            impact_direction=impact["impact_direction"],
            affected_symbols=impact["affected_symbols"],
            urgency=impact["urgency"],
            impact_rationale=impact["impact_rationale"],
            analyzed=False,
        )

    def get_priority_items(
        self,
        limit: int = 25,
        min_impact: float = 0.0,
        unanalyzed_only: bool = False,
    ) -> list[RSSItemRecord]:
        """Return RSS items ordered by portfolio impact probability and recency."""
        clauses = ["impact_score >= ?"]
        params: list[Any] = [min_impact]
        if unanalyzed_only:
            clauses.append("analyzed = 0")
        where_sql = " AND ".join(clauses)

        with self.db.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT * FROM rss_items
                WHERE {where_sql}
                ORDER BY impact_score DESC, id DESC
                LIMIT ?
                """,
                (*params, limit),
            ).fetchall()

        items: list[RSSItemRecord] = []
        for r in rows:
            d = dict(r)
            try:
                syms = json.loads(d.pop("affected_symbols_json", "[]") or "[]")
            except json.JSONDecodeError:
                syms = []
            d["affected_symbols"] = syms
            d["analyzed"] = bool(d.get("analyzed", 0))
            items.append(RSSItemRecord(**d))
        return items

    def update_item_analysis(
        self,
        item_id: int,
        impact_score: float,
        impact_direction: str,
        affected_symbols: list[str],
        urgency: str,
        impact_rationale: str,
    ) -> None:
        with self.db.connect() as conn:
            conn.execute(
                """
                UPDATE rss_items
                SET impact_score = ?,
                    impact_direction = ?,
                    affected_symbols_json = ?,
                    urgency = ?,
                    impact_rationale = ?,
                    analyzed = 1
                WHERE id = ?
                """,
                (
                    round(min(max(impact_score, 0.0), 1.0), 3),
                    impact_direction,
                    json.dumps(affected_symbols),
                    urgency,
                    impact_rationale,
                    item_id,
                ),
            )
