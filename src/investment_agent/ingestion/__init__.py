"""RSS ingestion module exports."""

from investment_agent.ingestion.rss import (
    RSSIngestor,
    RSSItemRecord,
    estimate_portfolio_impact,
)

__all__ = ["RSSIngestor", "RSSItemRecord", "estimate_portfolio_impact"]
