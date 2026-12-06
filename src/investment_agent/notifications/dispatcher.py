"""Multi-channel Notification Dispatcher (Discord, Slack, Email SMTP, Desktop & In-App)."""

from __future__ import annotations

import asyncio
import html
import json
import smtplib
import sys
from email.message import EmailMessage
from typing import Any

import httpx
from pydantic import BaseModel, Field

from investment_agent.config import AppSettings
from investment_agent.db import StateDatabase, utc_now_iso


class InvestmentAlertPayload(BaseModel):
    """Structured notification payload advising WHEN and WHERE best to invest."""

    title: str
    message: str
    severity: str = "high"  # "info" | "moderate" | "high" | "critical"
    action_type: str = "BUY"  # "BUY" | "ACCUMULATE_DCA" | "HOLD" | "TRIM" | "HEDGE" | "INFO"
    target_asset: str = ""
    allocated_amount: float = 0.0
    currency: str = "USD"
    optimal_timing: str = ""
    impact_score: float = 0.0
    historical_precedent: str = ""
    run_id: int | None = None


class NotificationDispatcher:
    """Dispatches investment timing & allocation notifications across all configured channels."""

    def __init__(self, db: StateDatabase, settings: AppSettings) -> None:
        self.db = db
        self.settings = settings

    def update_settings(self, settings: AppSettings) -> None:
        self.settings = settings

    async def send_discord(self, alert: InvestmentAlertPayload) -> tuple[bool, str]:
        url = self.settings.discord_webhook_url.strip()
        if not url:
            return False, "discord_not_configured"

        color_map = {
            "critical": 0xEF4444,
            "high": 0x10B981,
            "moderate": 0xF59E0B,
            "info": 0x3B82F6,
        }
        embed = {
            "title": f"[{alert.action_type}] {alert.title}",
            "description": alert.message[:1800],
            "color": color_map.get(alert.severity, 0x3B82F6),
            "fields": [
                {
                    "name": "Where Best to Invest",
                    "value": alert.target_asset or "Portfolio-wide",
                    "inline": True,
                },
                {
                    "name": "Allocated Budget",
                    "value": f"{alert.currency} {alert.allocated_amount:,.2f}",
                    "inline": True,
                },
                {
                    "name": "Portfolio Impact Chance",
                    "value": f"{alert.impact_score * 100:.0f}%",
                    "inline": True,
                },
                {
                    "name": "When Best to Invest (Timing)",
                    "value": alert.optimal_timing or "Standard staged schedule",
                    "inline": False,
                },
            ],
            "footer": {"text": "Personal AI Investment Agent"},
        }
        if alert.historical_precedent:
            embed["fields"].append(
                {
                    "name": "Historical Precedent",
                    "value": alert.historical_precedent[:900],
                    "inline": False,
                }
            )

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(url, json={"embeds": [embed]})
                resp.raise_for_status()
            return True, "discord"
        except Exception as exc:
            return False, f"discord_error:{exc}"

    async def send_slack(self, alert: InvestmentAlertPayload) -> tuple[bool, str]:
        url = self.settings.slack_webhook_url.strip()
        if not url:
            return False, "slack_not_configured"

        blocks: list[dict[str, Any]] = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"Investment Alert: [{alert.action_type}] {alert.title}"[:145],
                },
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Where to Invest:*\n`{alert.target_asset or 'Multi-Asset'}`"},
                    {"type": "mrkdwn", "text": f"*Budget Allocated:*\n*{alert.currency} {alert.allocated_amount:,.2f}*"},
                    {"type": "mrkdwn", "text": f"*Impact Probability:*\n{alert.impact_score * 100:.0f}%"},
                    {"type": "mrkdwn", "text": f"*Optimal Timing:*\n{alert.optimal_timing or 'Staged DCA'}"},
                ],
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": alert.message[:2500]},
            },
        ]
        if alert.historical_precedent:
            blocks.append(
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Historical Evidence:* {alert.historical_precedent[:800]}",
                        }
                    ],
                }
            )

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(
                    url,
                    json={"text": f"[{alert.action_type}] {alert.title}", "blocks": blocks},
                )
                resp.raise_for_status()
            return True, "slack"
        except Exception as exc:
            return False, f"slack_error:{exc}"

    def _send_email_sync(self, alert: InvestmentAlertPayload) -> tuple[bool, str]:
        s = self.settings
        if not (s.smtp_host and s.smtp_to_email and (s.smtp_from_email or s.smtp_username)):
            return False, "email_not_configured"

        sender = s.smtp_from_email or s.smtp_username
        msg = EmailMessage()
        msg["Subject"] = f"[Investment Agent - {alert.action_type}] {alert.title}"
        msg["From"] = sender
        msg["To"] = s.smtp_to_email

        plain_body = (
            f"{alert.title}\n"
            f"{'=' * len(alert.title)}\n"
            f"Action: {alert.action_type}\n"
            f"Where Best to Invest: {alert.target_asset or 'Portfolio-wide'}\n"
            f"Allocated Budget: {alert.currency} {alert.allocated_amount:,.2f}\n"
            f"Portfolio Impact Chance: {alert.impact_score * 100:.0f}%\n"
            f"When Best to Invest: {alert.optimal_timing}\n\n"
            f"Analysis:\n{alert.message}\n\n"
            f"Historical Evidence:\n{alert.historical_precedent}\n"
        )
        msg.set_content(plain_body)

        safe_title = html.escape(alert.title)
        safe_msg = html.escape(alert.message).replace("\n", "<br>")
        safe_hist = html.escape(alert.historical_precedent).replace("\n", "<br>")
        safe_timing = html.escape(alert.optimal_timing)
        safe_asset = html.escape(alert.target_asset or "Portfolio-wide")

        html_body = f"""
        <html>
          <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #0f172a; background: #f8fafc; padding: 20px;">
            <div style="max-width: 640px; margin: 0 auto; background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 24px;">
              <div style="font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: #059669; font-weight: 700;">
                Personal Investment Agent &bull; {html.escape(alert.action_type)}
              </div>
              <h2 style="margin: 8px 0 16px; color: #0f172a;">{safe_title}</h2>
              <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px; background: #f1f5f9; border-radius: 8px;">
                <tr>
                  <td style="padding: 10px 14px;"><strong>Where to Invest:</strong><br>{safe_asset}</td>
                  <td style="padding: 10px 14px;"><strong>Budget Allocated:</strong><br>{html.escape(alert.currency)} {alert.allocated_amount:,.2f}</td>
                  <td style="padding: 10px 14px;"><strong>Impact Chance:</strong><br>{alert.impact_score * 100:.0f}%</td>
                </tr>
                <tr>
                  <td colspan="3" style="padding: 10px 14px; border-top: 1px solid #cbd5e1;">
                    <strong>When Best to Invest (Timing):</strong> {safe_timing}
                  </td>
                </tr>
              </table>
              <p style="line-height: 1.6;">{safe_msg}</p>
              {"<div style='margin-top:14px;padding:12px;background:#eff6ff;border-left:4px solid #3b82f6;font-size:13px;'><strong>Historical Precedent:</strong><br>" + safe_hist + "</div>" if safe_hist else ""}
            </div>
          </body>
        </html>
        """
        msg.add_alternative(html_body, subtype="html")

        try:
            with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=15) as server:
                if s.smtp_use_tls:
                    server.starttls()
                if s.smtp_username and s.smtp_password:
                    server.login(s.smtp_username, s.smtp_password)
                server.send_message(msg)
            return True, "email"
        except Exception as exc:
            return False, f"email_error:{exc}"

    async def send_desktop_toast(self, alert: InvestmentAlertPayload) -> tuple[bool, str]:
        """Fire a non-blocking OS desktop notification (Windows balloon/toast)."""
        if not self.settings.enable_desktop_notifications:
            return False, "desktop_disabled"
        if sys.platform != "win32":
            return False, "desktop_unsupported_os"

        safe_title = alert.title.replace("'", "")[:60]
        safe_body = (
            f"{alert.target_asset}: {alert.currency} {alert.allocated_amount:,.0f} | "
            f"{alert.optimal_timing}"
        ).replace("'", "")[:180]

        ps_script = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$n = New-Object System.Windows.Forms.NotifyIcon; "
            "$n.Icon = [System.Drawing.SystemIcons]::Information; "
            "$n.Visible = $true; "
            f"$n.ShowBalloonTip(5000, '{safe_title}', '{safe_body}', [System.Windows.Forms.ToolTipIcon]::Info); "
            "Start-Sleep -Milliseconds 1200; "
            "$n.Dispose()"
        )
        try:
            proc = await asyncio.create_subprocess_exec(
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-WindowStyle",
                "Hidden",
                "-Command",
                ps_script,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await asyncio.wait_for(proc.wait(), timeout=4.0)
            return True, "desktop"
        except Exception:
            return False, "desktop_skipped"

    async def dispatch(
        self,
        alert: InvestmentAlertPayload,
        include_desktop: bool = True,
    ) -> dict[str, Any]:
        """Persist alert to In-App feed and dispatch concurrently to external channels."""
        channels_sent: list[str] = ["in_app"]
        delivery_details: dict[str, str] = {"in_app": "stored"}

        tasks = [
            self.send_discord(alert),
            self.send_slack(alert),
            asyncio.to_thread(self._send_email_sync, alert),
        ]
        if include_desktop:
            tasks.append(self.send_desktop_toast(alert))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        for res in results:
            if isinstance(res, tuple):
                ok, label = res
                if ok:
                    channels_sent.append(label)
                    delivery_details[label] = "sent"
                else:
                    delivery_details[label.split(":")[0]] = label

        now = utc_now_iso()
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO notifications (
                    created_at, title, message, severity, action_type,
                    target_asset, allocated_amount, optimal_timing,
                    impact_score, channels_sent_json, is_read, run_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    now,
                    alert.title,
                    alert.message,
                    alert.severity,
                    alert.action_type,
                    alert.target_asset,
                    round(alert.allocated_amount, 2),
                    alert.optimal_timing,
                    round(alert.impact_score, 3),
                    json.dumps(channels_sent),
                    alert.run_id,
                ),
            )
            notif_id = cur.lastrowid

        return {
            "id": notif_id,
            "created_at": now,
            "channels_sent": channels_sent,
            "delivery_details": delivery_details,
        }

    def list_notifications(self, limit: int = 40, unread_only: bool = False) -> list[dict[str, Any]]:
        query = "SELECT * FROM notifications"
        if unread_only:
            query += " WHERE is_read = 0"
        query += " ORDER BY id DESC LIMIT ?"
        with self.db.connect() as conn:
            rows = conn.execute(query, (limit,)).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            try:
                d["channels_sent"] = json.loads(d.pop("channels_sent_json", "[]") or "[]")
            except json.JSONDecodeError:
                d["channels_sent"] = ["in_app"]
            d["is_read"] = bool(d.get("is_read", 0))
            out.append(d)
        return out

    def mark_read(self, notification_id: int | None = None) -> None:
        with self.db.connect() as conn:
            if notification_id is None:
                conn.execute("UPDATE notifications SET is_read = 1")
            else:
                conn.execute(
                    "UPDATE notifications SET is_read = 1 WHERE id = ?",
                    (notification_id,),
                )
