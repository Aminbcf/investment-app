import React from "react";

const TABS = [
  { id: "home", label: "Monthly Plan" },
  { id: "chat", label: "Ask Coach" },
  { id: "investments", label: "My Investments" },
  { id: "news", label: "Market News" },
  { id: "guides", label: "Rules & Guides" },
  { id: "alerts", label: "Alerts & Settings" },
];

export default function TopNavbar({
  activeTab,
  setActiveTab,
  unreadAlerts,
  autoRefresh,
  setAutoRefresh,
  lastUpdated,
  onOpenStartFresh,
}) {
  return (
    <nav className="navbar navbar-expand-lg bg-white border-bottom sticky-top py-2">
      <div className="container">
        <button
          type="button"
          className="navbar-brand btn btn-link text-decoration-none fw-bold text-dark d-flex align-items-center gap-2 p-0"
          onClick={() => setActiveTab("home")}
        >
          <span className="badge rounded-3 bg-success px-2 py-1 fs-6">&euro;</span>
          <span>Euro Coach</span>
        </button>

        <div className="d-flex flex-wrap align-items-center gap-1 my-1">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`btn btn-sm rounded-pill px-3 ${
                activeTab === tab.id ? "btn-dark fw-semibold" : "btn-light text-secondary"
              }`}
            >
              {tab.label}
              {tab.id === "alerts" && unreadAlerts > 0 && (
                <span className="badge rounded-pill bg-danger ms-1">{unreadAlerts}</span>
              )}
            </button>
          ))}
        </div>

        <div className="d-flex align-items-center gap-2">
          <button
            type="button"
            onClick={() => setAutoRefresh(!autoRefresh)}
            className="btn btn-sm btn-outline-secondary rounded-pill"
            title={lastUpdated ? `Last synced: ${lastUpdated}` : "Live auto-refresh"}
          >
            <span
              className={`d-inline-block rounded-circle me-1 ${
                autoRefresh ? "bg-success" : "bg-warning"
              }`}
              style={{ width: 8, height: 8 }}
            />
            {autoRefresh ? "Auto-refresh On" : "Paused"}
          </button>
          <button
            type="button"
            onClick={onOpenStartFresh}
            className="btn btn-sm btn-outline-danger rounded-pill"
          >
            Start Fresh (0 &euro;)
          </button>
        </div>
      </div>
    </nav>
  );
}
