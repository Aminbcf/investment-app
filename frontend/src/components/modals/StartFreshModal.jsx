import React, { useState } from "react";
import { api } from "../../api.js";
import BootstrapModal from "./BootstrapModal.jsx";

export default function StartFreshModal({ show, onClose, onResetDone }) {
  const [budget, setBudget] = useState(300);
  const [style, setStyle] = useState("conservative");
  const [reinvestPct, setReinvestPct] = useState(25);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await api("/api/system/reset-fresh", {
      method: "POST",
      body: JSON.stringify({
        monthly_budget_eur: Number(budget),
        risk_profile: style,
        reinvest_gain_pct: Number(reinvestPct),
      }),
    });
    onResetDone("Cleared everything! Starting fresh at 0,00 €.");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Start Fresh as a New Investor (0,00 €)" onClose={onClose}>
      <p className="small text-secondary mb-3">
        Clears all sample investments, past alerts, and chat history so you start cleanly at{" "}
        <strong>0,00 &euro;</strong>, while keeping your helpful French investing guides.
      </p>
      <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
        <div>
          <label className="form-label small fw-semibold">
            First Month&apos;s Budget (&euro;)
          </label>
          <input
            type="number"
            min="10"
            step="10"
            className="form-control"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
            required
          />
        </div>

        <div>
          <label className="form-label small fw-semibold">Starting Comfort Style</label>
          <select
            className="form-select"
            value={style}
            onChange={(e) => setStyle(e.target.value)}
          >
            <option value="conservative">Calm &amp; Stabler Markets (Recommended)</option>
            <option value="balanced">Balanced Mix</option>
            <option value="growth">Long-Term Growth</option>
          </select>
        </div>

        <div>
          <label className="form-label small fw-semibold">
            % of future profits to reinvest each month
          </label>
          <input
            type="number"
            min="0"
            max="100"
            step="5"
            className="form-control"
            value={reinvestPct}
            onChange={(e) => setReinvestPct(e.target.value)}
            required
          />
        </div>

        <div className="d-flex justify-content-end gap-2 pt-2">
          <button type="button" className="btn btn-light" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-danger fw-semibold">
            Clear All &amp; Start at 0 &euro;
          </button>
        </div>
      </form>
    </BootstrapModal>
  );
}
