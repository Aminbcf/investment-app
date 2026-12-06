"""Background APScheduler service for periodic RSS monitoring and agent execution."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from investment_agent.agent.orchestrator import InvestmentAgentOrchestrator

logger = logging.getLogger(__name__)


class AgentBackgroundScheduler:
    """Manages periodic background RSS polling and autonomous investment analysis."""

    JOB_ID = "investment_agent_periodic_cycle"

    def __init__(
        self,
        orchestrator: InvestmentAgentOrchestrator,
        interval_minutes: int = 30,
    ) -> None:
        self.orchestrator = orchestrator
        self.interval_minutes = max(1, int(interval_minutes))
        self.scheduler = AsyncIOScheduler(timezone="UTC")
        self.last_run_at: str | None = None
        self.last_error: str | None = None
        self.is_executing: bool = False

    async def _scheduled_tick(self) -> None:
        if self.is_executing:
            return
        self.is_executing = True
        try:
            await self.orchestrator.run_cycle(
                poll_rss=True,
                search_web_evidence=True,
                refresh_market=True,
                trigger_source="scheduled_background",
            )
            self.last_run_at = datetime.now(timezone.utc).isoformat()
            self.last_error = None
        except Exception as exc:
            self.last_error = str(exc)
            logger.exception("Scheduled investment agent cycle failed: %s", exc)
        finally:
            self.is_executing = False

    def start(self, paused: bool = False) -> None:
        if not self.scheduler.running:
            self.scheduler.start(paused=paused)
        self.scheduler.add_job(
            self._scheduled_tick,
            trigger=IntervalTrigger(minutes=self.interval_minutes),
            id=self.JOB_ID,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

    def pause(self) -> None:
        job = self.scheduler.get_job(self.JOB_ID)
        if job:
            job.pause()

    def resume(self) -> None:
        job = self.scheduler.get_job(self.JOB_ID)
        if job:
            job.resume()

    def reschedule(self, interval_minutes: int) -> None:
        self.interval_minutes = max(1, int(interval_minutes))
        if self.scheduler.running:
            self.scheduler.reschedule_job(
                self.JOB_ID,
                trigger=IntervalTrigger(minutes=self.interval_minutes),
            )

    def status(self) -> dict[str, Any]:
        job = self.scheduler.get_job(self.JOB_ID) if self.scheduler.running else None
        next_run = job.next_run_time.isoformat() if (job and job.next_run_time) else None
        return {
            "scheduler_running": bool(self.scheduler.running and job and job.next_run_time is not None),
            "interval_minutes": self.interval_minutes,
            "next_run_at": next_run,
            "last_run_at": self.last_run_at,
            "is_executing": self.is_executing,
            "last_error": self.last_error,
        }
