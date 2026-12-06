import React, { useEffect, useState } from "react";
import { api } from "../../api.js";
import BootstrapModal from "./BootstrapModal.jsx";

export default function MonthlyBudgetModal({ show, onClose, overview, onSaved }) {
  const [monthKey, setMonthKey] = useState("");
  const [baseBudget, setBaseBudget] = useState(500);
  const [reinvestPct, setReinvestPct] = useState(25);
  const [manualGain, setManualGain] = useState("");

  useEffect(() => {
    if (!overview || !show) return;
    const mb = overview.portfolio?.monthly_budget || {};
    const bp = overview.budget_plan || {};
    setMonthKey(mb.month_key || bp.month_key || "");
    setBaseBudget(mb.base_budget ?? bp.base_monthly_budget ?? 500);
    setReinvestPct(mb.reinvest_gain_pct ?? bp.reinvest_gain_pct ?? 25);
    setManualGain(
      mb.realized_monthly_gain !== null && mb.realized_monthly_gain !== undefined
        ? String(mb.realized_monthly_gain)
        : ""
    );
  }, [overview, show]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const raw = manualGain.trim();
    await api("/api/budget/monthly", {
      method: "POST",
      body: JSON.stringify({
        month_key: monthKey,
        base_budget: Number(baseBudget),
        reinvest_gain_pct: Number(reinvestPct),
        realized_monthly_gain: raw === "" ? null : Number(raw),
        clear_manual_gain: raw === "",
      }),
    });
    onSaved("Monthly Euro budget updated!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Set Monthly Budget (€)" onClose={onClose}>
      <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
        <div className="row g-2">
          <div className="col-6">
            <label className="form-label small fw-semibold">Month</label>
            <input
              type="month"
              className="form-control"
              value={monthKey}
              onChange={(e) => setMonthKey(e.target.value)}
              required
            />
          </div>
          <div className="col-6">
            <label className="form-label small fw-semibold">Base Budget (&euro;)</label>
            <input
              type="number"
              step="10"
              min="0"
              className="form-control"
              value={baseBudget}
              onChange={(e) => setBaseBudget(e.target.value)}
              required
            />
          </div>
        </div>

        <div>
          <label className="form-label small fw-semibold">
            When in profit: % of gain to reinvest this month
          </label>
          <input
            type="number"
            step="5"
            min="0"
            max="100"
            className="form-control"
            value={reinvestPct}
            onChange={(e) => setReinvestPct(e.target.value)}
            required
          />
          <div className="form-text">
            If your portfolio is down, 0 &euro; is added and Hold &amp; Protect activates automatically.
          </div>
        </div>

        <div>
          <label className="form-label small fw-semibold">
            Optional: Override this month&apos;s gain/loss (&euro;)
          </label>
          <input
            type="number"
            step="any"
            className="form-control"
            placeholder="Leave blank to use live portfolio gain/loss"
            value={manualGain}
            onChange={(e) => setManualGain(e.target.value)}
          />
        </div>

        <div className="d-flex justify-content-end gap-2 pt-2">
          <button type="button" className="btn btn-light" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-success fw-semibold">
            Save Budget
          </button>
        </div>
      </form>
    </BootstrapModal>
  );
}
