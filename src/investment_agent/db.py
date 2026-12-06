"""SQLite persistence layer for EUR/France portfolio, monthly budgets, RSS, runs, alerts & chat."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def current_month_key() -> str:
    return datetime.now().strftime("%Y-%m")


DEFAULT_RSS_FEEDS: list[dict[str, Any]] = [
    {
        "name": "ECB (European Central Bank) Press Releases",
        "url": "https://www.ecb.europa.eu/rss/press.html",
        "category": "bonds_cash",
        "priority": 10,
    },
    {
        "name": "BFM Bourse — Actualités Marchés & PEA",
        "url": "https://www.tradingsat.com/rssbourse.xml",
        "category": "stocks_etfs",
        "priority": 10,
    },
    {
        "name": "Investing.com France — Actions & Bourse",
        "url": "https://fr.investing.com/rss/news_25.rss",
        "category": "stocks_etfs",
        "priority": 9,
    },
    {
        "name": "Yahoo Finance Global Market News",
        "url": "https://finance.yahoo.com/news/rssindex",
        "category": "stocks_etfs",
        "priority": 9,
    },
    {
        "name": "CNBC Economy & Central Banks",
        "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258",
        "category": "bonds_cash",
        "priority": 8,
    },
    {
        "name": "Investing.com Gold & Commodities",
        "url": "https://www.investing.com/rss/news_11.rss",
        "category": "commodities",
        "priority": 9,
    },
    {
        "name": "Investing.com Euro & Forex",
        "url": "https://www.investing.com/rss/news_1.rss",
        "category": "forex_macro",
        "priority": 8,
    },
]


DEFAULT_HOLDINGS: list[dict[str, Any]] = [
    {
        "symbol": "CW8.PA",
        "name": "Amundi MSCI World UCITS ETF (EUR)",
        "asset_class": "stocks_etfs",
        "wrapper": "PEA",
        "quantity": 12.0,
        "avg_cost": 485.00,
        "current_price": 532.50,
        "currency": "EUR",
        "sector": "Global Developed Stocks",
        "notes": "Core global stock fund inside tax-advantaged French PEA",
    },
    {
        "symbol": "ESE.PA",
        "name": "BNP Paribas Easy S&P 500 UCITS ETF (EUR)",
        "asset_class": "stocks_etfs",
        "wrapper": "PEA",
        "quantity": 110.0,
        "avg_cost": 23.40,
        "current_price": 26.85,
        "currency": "EUR",
        "sector": "US Large-Cap Stocks",
        "notes": "Low-fee S&P 500 ETF in EUR eligible for PEA",
    },
    {
        "symbol": "CSH2.PA",
        "name": "Amundi Smart Overnight Return EUR (Cash Reserve)",
        "asset_class": "bonds_cash",
        "wrapper": "PEA",
        "quantity": 3.0,
        "avg_cost": 1035.00,
        "current_price": 1054.20,
        "currency": "EUR",
        "sector": "Euro Money Market / Safe Cash",
        "notes": "Safe Euro interest-earning cash reserve waiting for opportunities",
    },
    {
        "symbol": "MTH.PA",
        "name": "Amundi Euro Government Bond 7-10Y UCITS ETF",
        "asset_class": "bonds_cash",
        "wrapper": "Assurance-Vie",
        "quantity": 12.0,
        "avg_cost": 162.00,
        "current_price": 166.40,
        "currency": "EUR",
        "sector": "Eurozone Sovereign Bonds",
        "notes": "Steady Eurozone government bonds cushion when ECB cuts rates",
    },
    {
        "symbol": "4GLD.DE",
        "name": "Xetra-Gold Physical ETC (EUR)",
        "asset_class": "commodities",
        "wrapper": "CTO",
        "quantity": 25.0,
        "avg_cost": 71.50,
        "current_price": 81.20,
        "currency": "EUR",
        "sector": "Physical Gold in Euro",
        "notes": "Inflation and crisis protection priced in Euros",
    },
]


DEFAULT_BUDGET_PROFILE: dict[str, Any] = {
    "total_budget": 500.0,
    "monthly_contribution": 500.0,
    "reinvest_gain_pct": 25.0,
    "emergency_reserve_pct": 25.0,
    "max_single_position_pct": 40.0,
    "risk_profile": "conservative",
    "target_weights": {
        "safe_cash": 25.0,
        "bonds_cash": 25.0,
        "stable_equities": 20.0,
        "stocks_etfs": 15.0,
        "real_assets": 5.0,
        "commodities": 10.0,
    },
    "currency": "EUR",
}


class StateDatabase:
    """Thread-safe SQLite database wrapper for agent state."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS holdings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    asset_class TEXT NOT NULL,
                    wrapper TEXT NOT NULL DEFAULT 'PEA',
                    quantity REAL NOT NULL DEFAULT 0,
                    avg_cost REAL NOT NULL DEFAULT 0,
                    current_price REAL NOT NULL DEFAULT 0,
                    currency TEXT NOT NULL DEFAULT 'EUR',
                    sector TEXT NOT NULL DEFAULT '',
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS budget_config (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    total_budget REAL NOT NULL,
                    monthly_contribution REAL NOT NULL,
                    reinvest_gain_pct REAL NOT NULL DEFAULT 25.0,
                    emergency_reserve_pct REAL NOT NULL,
                    max_single_position_pct REAL NOT NULL,
                    risk_profile TEXT NOT NULL,
                    target_weights_json TEXT NOT NULL,
                    currency TEXT NOT NULL DEFAULT 'EUR',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS monthly_budgets (
                    month_key TEXT PRIMARY KEY,
                    base_budget REAL NOT NULL,
                    reinvest_gain_pct REAL NOT NULL DEFAULT 25.0,
                    realized_monthly_gain REAL,
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS rss_feeds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    url TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    priority INTEGER NOT NULL DEFAULT 5,
                    enabled INTEGER NOT NULL DEFAULT 1,
                    last_fetched_at TEXT,
                    last_error TEXT
                );

                CREATE TABLE IF NOT EXISTS rss_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    guid_hash TEXT NOT NULL UNIQUE,
                    feed_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    link TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    ingested_at TEXT NOT NULL,
                    impact_score REAL DEFAULT 0,
                    impact_direction TEXT DEFAULT 'neutral',
                    affected_symbols_json TEXT DEFAULT '[]',
                    urgency TEXT DEFAULT 'monitor',
                    impact_rationale TEXT DEFAULT '',
                    analyzed INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS agent_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    status TEXT NOT NULL,
                    trigger_source TEXT NOT NULL DEFAULT 'manual',
                    llm_provider TEXT NOT NULL DEFAULT '',
                    llm_model TEXT NOT NULL DEFAULT '',
                    rss_items_scanned INTEGER NOT NULL DEFAULT 0,
                    high_impact_count INTEGER NOT NULL DEFAULT 0,
                    summary TEXT NOT NULL DEFAULT '',
                    decisions_json TEXT NOT NULL DEFAULT '[]',
                    budget_plan_json TEXT NOT NULL DEFAULT '{}',
                    evidence_json TEXT NOT NULL DEFAULT '[]',
                    rag_context_json TEXT NOT NULL DEFAULT '[]',
                    error_message TEXT
                );

                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    severity TEXT NOT NULL DEFAULT 'info',
                    action_type TEXT NOT NULL DEFAULT 'INFO',
                    target_asset TEXT NOT NULL DEFAULT '',
                    allocated_amount REAL NOT NULL DEFAULT 0,
                    optimal_timing TEXT NOT NULL DEFAULT '',
                    impact_score REAL NOT NULL DEFAULT 0,
                    channels_sent_json TEXT NOT NULL DEFAULT '[]',
                    is_read INTEGER NOT NULL DEFAULT 0,
                    run_id INTEGER
                );

                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    provider TEXT NOT NULL DEFAULT '',
                    metadata_json TEXT NOT NULL DEFAULT '{}'
                );
                """
            )
            self._run_migrations(conn)
            self._seed_defaults(conn)

    def _run_migrations(self, conn: sqlite3.Connection) -> None:
        """Safely add new columns and upgrade untouched initial USD seed data to France/EUR."""
        holding_cols = {
            r["name"] for r in conn.execute("PRAGMA table_info(holdings)").fetchall()
        }
        if "wrapper" not in holding_cols:
            conn.execute("ALTER TABLE holdings ADD COLUMN wrapper TEXT NOT NULL DEFAULT 'PEA'")

        budget_cols = {
            r["name"] for r in conn.execute("PRAGMA table_info(budget_config)").fetchall()
        }
        if "reinvest_gain_pct" not in budget_cols:
            conn.execute(
                "ALTER TABLE budget_config ADD COLUMN reinvest_gain_pct REAL NOT NULL DEFAULT 25.0"
            )

        # If the DB only has the untouched old USD starter seed, replace cleanly with France/EUR
        b_row = conn.execute("SELECT currency, total_budget FROM budget_config WHERE id = 1").fetchone()
        if b_row and b_row["currency"] == "USD" and float(b_row["total_budget"]) == 10000.0:
            syms = {r["symbol"] for r in conn.execute("SELECT symbol FROM holdings").fetchall()}
            if syms == {"VOO", "QQQ", "SGOV", "IEF", "GLD", "DBC"}:
                conn.execute("DELETE FROM holdings")
                conn.execute("DELETE FROM budget_config")
                conn.execute("DELETE FROM rss_feeds")

    def _seed_defaults(self, conn: sqlite3.Connection) -> None:
        now = utc_now_iso()
        m_key = current_month_key()

        row = conn.execute("SELECT COUNT(*) AS c FROM budget_config").fetchone()
        if row["c"] == 0:
            conn.execute(
                """
                INSERT INTO budget_config (
                    id, total_budget, monthly_contribution, reinvest_gain_pct,
                    emergency_reserve_pct, max_single_position_pct, risk_profile,
                    target_weights_json, currency, updated_at
                ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_BUDGET_PROFILE["total_budget"],
                    DEFAULT_BUDGET_PROFILE["monthly_contribution"],
                    DEFAULT_BUDGET_PROFILE["reinvest_gain_pct"],
                    DEFAULT_BUDGET_PROFILE["emergency_reserve_pct"],
                    DEFAULT_BUDGET_PROFILE["max_single_position_pct"],
                    DEFAULT_BUDGET_PROFILE["risk_profile"],
                    json.dumps(DEFAULT_BUDGET_PROFILE["target_weights"]),
                    DEFAULT_BUDGET_PROFILE["currency"],
                    now,
                ),
            )

        m_row = conn.execute(
            "SELECT COUNT(*) AS c FROM monthly_budgets WHERE month_key = ?", (m_key,)
        ).fetchone()
        if m_row["c"] == 0:
            conn.execute(
                """
                INSERT INTO monthly_budgets (
                    month_key, base_budget, reinvest_gain_pct, realized_monthly_gain, notes, updated_at
                ) VALUES (?, ?, ?, NULL, 'Monthly EUR investment plan', ?)
                """,
                (
                    m_key,
                    DEFAULT_BUDGET_PROFILE["monthly_contribution"],
                    DEFAULT_BUDGET_PROFILE["reinvest_gain_pct"],
                    now,
                ),
            )

        row = conn.execute("SELECT COUNT(*) AS c FROM rss_feeds").fetchone()
        if row["c"] == 0:
            for feed in DEFAULT_RSS_FEEDS:
                conn.execute(
                    """
                    INSERT INTO rss_feeds (name, url, category, priority, enabled)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    (feed["name"], feed["url"], feed["category"], feed["priority"]),
                )

        row = conn.execute("SELECT COUNT(*) AS c FROM holdings").fetchone()
        if row["c"] == 0:
            for h in DEFAULT_HOLDINGS:
                conn.execute(
                    """
                    INSERT INTO holdings (
                        symbol, name, asset_class, wrapper, quantity, avg_cost,
                        current_price, currency, sector, notes, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        h["symbol"],
                        h["name"],
                        h["asset_class"],
                        h["wrapper"],
                        h["quantity"],
                        h["avg_cost"],
                        h["current_price"],
                        h["currency"],
                        h["sector"],
                        h["notes"],
                        now,
                    ),
                )
