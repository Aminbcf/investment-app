"""Command-line interface for the Personal AI Investment Agent."""

from __future__ import annotations

import argparse
import asyncio
import json

import uvicorn

from investment_agent.agent.orchestrator import InvestmentAgentOrchestrator
from investment_agent.config import get_settings
from investment_agent.db import StateDatabase
from investment_agent.llm import create_llm
from investment_agent.rag.vector_store import LocalVectorStore


def cmd_serve(args: argparse.Namespace) -> None:
    settings = get_settings()
    host = args.host or settings.host
    port = args.port or settings.port
    print(f"Starting Personal Investment Agent Dashboard & Scheduler at http://{host}:{port}")
    uvicorn.run(
        "investment_agent.api.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=args.reload,
    )


def cmd_status(_args: argparse.Namespace) -> None:
    settings = get_settings()
    db = StateDatabase(settings.sqlite_path)
    vs = LocalVectorStore(settings.vector_db_path, auto_seed=True)
    orch = InvestmentAgentOrchestrator(settings=settings, db=db, vector_store=vs)
    summary = orch.portfolio_manager.get_portfolio_summary()
    llm = create_llm(settings)

    print("=== Personal AI Investment Agent Status ===")
    print(f"Active LLM Provider : {llm.provider_name} ({llm.model_name}) | Configured: {llm.is_configured()}")
    print(f"Portfolio Value     : {summary['currency']} {summary['total_market_value']:,.2f} "
          f"(P&L: {summary['total_unrealized_pnl']:+,.2f} / {summary['total_unrealized_pnl_pct']:+.2f}%)")
    print(f"Available Budget    : {summary['currency']} {summary['budget_config']['total_budget']:,.2f} "
          f"(Risk Profile: {summary['budget_config']['risk_profile']})")
    print(f"Local Vector DB     : {len(vs.list_documents())} documents ({vs.count_points()} chunks)")
    print(f"Enabled RSS Feeds   : {len(orch.rss_ingestor.list_feeds(enabled_only=True))}")


def cmd_run(args: argparse.Namespace) -> None:
    settings = get_settings()
    db = StateDatabase(settings.sqlite_path)
    vs = LocalVectorStore(settings.vector_db_path, auto_seed=True)
    orch = InvestmentAgentOrchestrator(settings=settings, db=db, vector_store=vs)
    result = asyncio.run(
        orch.run_cycle(
            poll_rss=not args.skip_rss,
            search_web_evidence=not args.skip_search,
            refresh_market=not args.skip_market,
            provider_override=args.provider,
            model_override=args.model,
            trigger_source="cli",
            force_notify=args.notify,
        )
    )
    print(json.dumps(result, indent=2))


def cmd_reset(args: argparse.Namespace) -> None:
    settings = get_settings()
    db = StateDatabase(settings.sqlite_path)
    vs = LocalVectorStore(settings.vector_db_path, auto_seed=True)
    vs.delete_by_category("decision_memory")
    orch = InvestmentAgentOrchestrator(settings=settings, db=db, vector_store=vs)
    out = orch.portfolio_manager.reset_fresh_start(
        monthly_budget_eur=args.budget,
        risk_profile=args.style,
    )
    print(
        f"Cleared all demo data! Portfolio is now EUR 0.00 | "
        f"First-month budget: EUR {out['budget_plan']['total_budget']:,.2f} ({args.style})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="invest-agent",
        description="Personal AI Investment Agent (RSS Priority + Google Historical Search + Vector DB + Budget & Alerts)",
    )
    sub = parser.add_subparsers(dest="command")

    p_serve = sub.add_parser("serve", help="Start Web Dashboard + Background Scheduler")
    p_serve.add_argument("--host", default=None, help="Bind host (default 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=None, help="Bind port (default 8000)")
    p_serve.add_argument("--reload", action="store_true", help="Enable auto-reload")
    p_serve.set_defaults(func=cmd_serve)

    p_run = sub.add_parser("run", help="Execute a single 6-stage investment agent cycle")
    p_run.add_argument("--provider", choices=["gemini", "openrouter"], default=None)
    p_run.add_argument("--model", default=None)
    p_run.add_argument("--skip-rss", action="store_true")
    p_run.add_argument("--skip-search", action="store_true")
    p_run.add_argument("--skip-market", action="store_true")
    p_run.add_argument("--notify", action="store_true", help="Force dispatch notifications")
    p_run.set_defaults(func=cmd_run)

    p_status = sub.add_parser("status", help="Display current portfolio, LLM, and Vector DB status")
    p_status.set_defaults(func=cmd_status)

    p_reset = sub.add_parser("reset", help="Clear all demo data and start fresh at 0 EUR")
    p_reset.add_argument("--budget", type=float, default=500.0, help="Starting monthly EUR budget")
    p_reset.add_argument(
        "--style",
        choices=["conservative", "balanced", "growth"],
        default="conservative",
        help="Starting comfort style (default: conservative / stabler markets)",
    )
    p_reset.set_defaults(func=cmd_reset)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        # Default to starting the web dashboard + background agent
        args.host = None
        args.port = None
        args.reload = False
        cmd_serve(args)
    else:
        args.func(args)


if __name__ == "__main__":
    main()
