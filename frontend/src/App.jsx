import React, { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import TopNavbar from "./components/TopNavbar.jsx";
import MonthlyPlanView from "./components/MonthlyPlanView.jsx";
import CoachChatView from "./components/CoachChatView.jsx";
import InvestmentsView from "./components/InvestmentsView.jsx";
import NewsView from "./components/NewsView.jsx";
import GuidesView from "./components/GuidesView.jsx";
import AlertsView from "./components/AlertsView.jsx";
import MonthlyBudgetModal from "./components/modals/MonthlyBudgetModal.jsx";
import StartFreshModal from "./components/modals/StartFreshModal.jsx";
import CatalogModal from "./components/modals/CatalogModal.jsx";
import HoldingModal from "./components/modals/HoldingModal.jsx";
import RiskMixModal from "./components/modals/RiskMixModal.jsx";
import {
  AiSettingsModal,
  NotifySettingsModal,
  ScenarioModal,
  NewsSourceModal,
  AddRuleModal,
  UploadGuideModal,
} from "./components/modals/SettingsModals.jsx";

export default function App() {
  const [tab, setTab] = useState("home");
  const [overview, setOverview] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [lastUpdated, setLastUpdated] = useState("");
  const [running, setRunning] = useState(false);
  const [toast, setToast] = useState("");
  const [modal, setModal] = useState(null);
  const [prefill, setPrefill] = useState(null);
  const [viewKey, setViewKey] = useState(0);
  const modalRef = useRef(null);
  modalRef.current = modal;

  const showToast = useCallback((msg) => {
    setToast(msg);
    setTimeout(() => setToast(""), 3500);
  }, []);

  const refresh = useCallback(async () => {
    const data = await api("/api/overview");
    setOverview(data);
    setLastUpdated(new Date().toLocaleTimeString("fr-FR"));
  }, []);

  useEffect(() => {
    refresh().catch(() => {});
  }, [refresh]);

  // Automatic refresh every 30s (skipped while a popup is open)
  useEffect(() => {
    if (!autoRefresh) return undefined;
    const id = setInterval(() => {
      if (!modalRef.current) refresh().catch(() => {});
    }, 30000);
    return () => clearInterval(id);
  }, [autoRefresh, refresh]);

  const saved = (msg) => {
    showToast(msg);
    setViewKey((k) => k + 1);
    refresh().catch(() => {});
  };

  const runPlan = async () => {
    setRunning(true);
    try {
      await api("/api/agent/run", {
        method: "POST",
        body: JSON.stringify({ poll_rss: true, search_web_evidence: true, refresh_market: true }),
      });
      showToast("Plan and news updated!");
      await refresh();
    } catch (e) {
      showToast(`Update issue: ${e.message}`);
    } finally {
      setRunning(false);
    }
  };

  const refreshPrices = async () => {
    await api("/api/portfolio/refresh-prices", { method: "POST" });
    saved("Prices updated!");
  };

  const removeHolding = async (symbol) => {
    await api(`/api/portfolio/holdings/${encodeURIComponent(symbol)}`, { method: "DELETE" });
    saved(`Removed ${symbol}`);
  };

  const close = () => setModal(null);
  const open = (name) => () => setModal(name);

  return (
    <>
      <TopNavbar
        activeTab={tab}
        setActiveTab={setTab}
        unreadAlerts={overview?.unread_alerts_count || 0}
        autoRefresh={autoRefresh}
        setAutoRefresh={setAutoRefresh}
        lastUpdated={lastUpdated}
        onOpenStartFresh={open("fresh")}
      />

      <main className="container py-4" key={viewKey}>
        {tab === "home" && (
          <MonthlyPlanView
            overview={overview}
            runningPlan={running}
            onRunPlan={runPlan}
            onOpenBudgetModal={open("budget")}
            onOpenCatalogModal={open("catalog")}
            onOpenRiskModal={open("risk")}
            onGoToChat={() => setTab("chat")}
          />
        )}
        {tab === "chat" && <CoachChatView />}
        {tab === "investments" && (
          <InvestmentsView
            portfolio={overview?.portfolio}
            onRefreshPrices={refreshPrices}
            onRemoveHolding={removeHolding}
            onOpenAddModal={() => { setPrefill(null); setModal("holding"); }}
            onOpenCatalogModal={open("catalog")}
          />
        )}
        {tab === "news" && (
          <NewsView onOpenScenarioModal={open("scenario")} onOpenSourceModal={open("source")} showToast={showToast} />
        )}
        {tab === "guides" && (
          <GuidesView onOpenAddRuleModal={open("rule")} onOpenUploadModal={open("upload")} showToast={showToast} />
        )}
        {tab === "alerts" && (
          <AlertsView onOpenAiModal={open("ai")} onOpenNotifyModal={open("notify")} onRefreshOverview={refresh} showToast={showToast} />
        )}
      </main>

      {toast && (
        <div className="toast show position-fixed top-0 end-0 m-3 text-bg-dark border-0" style={{ zIndex: 2000 }}>
          <div className="toast-body">{toast}</div>
        </div>
      )}

      <MonthlyBudgetModal show={modal === "budget"} onClose={close} overview={overview} onSaved={saved} />
      <StartFreshModal show={modal === "fresh"} onClose={close} onResetDone={saved} />
      <RiskMixModal show={modal === "risk"} onClose={close} overview={overview} onSaved={saved} />
      <CatalogModal
        show={modal === "catalog"}
        onClose={close}
        onSelectOption={(item) => { setPrefill(item); setModal("holding"); }}
      />
      <HoldingModal
        show={modal === "holding"}
        onClose={close}
        prefill={prefill}
        onOpenCatalog={() => setModal("catalog")}
        onSaved={saved}
      />
      <AiSettingsModal show={modal === "ai"} onClose={close} onSaved={saved} />
      <NotifySettingsModal show={modal === "notify"} onClose={close} onSaved={saved} />
      <ScenarioModal show={modal === "scenario"} onClose={close} onDone={saved} />
      <NewsSourceModal show={modal === "source"} onClose={close} onDone={saved} />
      <AddRuleModal show={modal === "rule"} onClose={close} onDone={saved} />
      <UploadGuideModal show={modal === "upload"} onClose={close} onDone={saved} />
    </>
  );
}
