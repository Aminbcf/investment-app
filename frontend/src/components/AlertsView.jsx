import React, { useEffect, useState } from "react";
import { api } from "../api.js";
import { fmtEuro } from "../utils/format.js";

export default function AlertsView({
  onOpenAiModal,
  onOpenNotifyModal,
  onRefreshOverview,
  showToast,
}) {
  const [alerts, setAlerts] = useState([]);

  const loadAlerts = async () => {
    const res = await api("/api/notifications?limit=30");
    setAlerts(res.notifications || []);
  };

  useEffect(() => {
    loadAlerts().catch(() => {});
  }, []);

  const handleTestAlert = async () => {
    await api("/api/notifications/test", { method: "POST" });
    showToast("Test alert sent!");
    await loadAlerts();
    onRefreshOverview();
  };

  const handleMarkRead = async () => {
    await api("/api/notifications/mark-read", { method: "POST" });
    showToast("Marked all alerts as read");
    await loadAlerts();
    onRefreshOverview();
  };

  return (
    <div>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 className="fw-bold mb-1">Alerts &amp; Settings</h3>
          <p className="text-secondary small mb-0">
            Configure your AI key or email/chat notifications using simple popup windows.
          </p>
        </div>
        <div className="d-flex flex-wrap gap-2">
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={handleTestAlert}>
            Send Test Alert
          </button>
          <button type="button" className="btn btn-outline-dark btn-sm" onClick={onOpenNotifyModal}>
            Email / Discord / Slack
          </button>
          <button type="button" className="btn btn-dark btn-sm fw-semibold" onClick={onOpenAiModal}>
            Connect AI (Gemini / OpenRouter)
          </button>
        </div>
      </div>

      <div className="card shadow-sm p-4">
        <div className="d-flex justify-content-between align-items-center mb-3">
          <h6 className="fw-bold mb-0">Recent Notifications</h6>
          <button type="button" className="btn btn-sm btn-link text-secondary" onClick={handleMarkRead}>
            Mark all as read
          </button>
        </div>

        {alerts.length === 0 ? (
          <p className="text-secondary small mb-0">
            No alerts yet. Click <strong>Send Test Alert</strong> above to try it out.
          </p>
        ) : (
          <div className="d-flex flex-column gap-2">
            {alerts.map((n) => (
              <div
                key={n.id}
                className={`border rounded-3 p-3 ${n.is_read ? "bg-white opacity-75" : "bg-light"}`}
              >
                <div className="d-flex justify-content-between align-items-center mb-1">
                  <span className="fw-bold">{n.title}</span>
                  <span className="fw-bold text-success">{fmtEuro(n.allocated_amount, "EUR")}</span>
                </div>
                <div className="small text-primary mb-1">When: {n.optimal_timing}</div>
                <div className="small text-secondary" style={{ whiteSpace: "pre-line" }}>
                  {n.message}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
