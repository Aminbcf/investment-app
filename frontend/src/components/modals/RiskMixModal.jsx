import React, { useEffect, useState } from "react";
import { api } from "../../api.js";
import BootstrapModal from "./BootstrapModal.jsx";

const PRESETS = {
  conservative: { safe_cash: 30, bonds_cash: 25, stable_equities: 20, stocks_etfs: 10, real_assets: 5, commodities: 10 },
  balanced: { safe_cash: 20, bonds_cash: 20, stable_equities: 25, stocks_etfs: 20, real_assets: 5, commodities: 10 },
  growth: { safe_cash: 10, bonds_cash: 15, stable_equities: 25, stocks_etfs: 35, real_assets: 5, commodities: 10 },
};

export default function RiskMixModal({ show, onClose, overview, onSaved }) {
  const [risk, setRisk] = useState("conservative");
  const [reserve, setReserve] = useState(25);
  const [weights, setWeights] = useState(PRESETS.conservative);

  useEffect(() => {
    if (!overview || !show) return;
    const cfg = overview.portfolio?.budget_config || {};
    setRisk(cfg.risk_profile || "conservative");
    setReserve(cfg.emergency_reserve_pct ?? 25);
    const tw = cfg.target_weights || {};
    setWeights({
      safe_cash: tw.safe_cash ?? 25,
      bonds_cash: tw.bonds_cash ?? 25,
      stable_equities: tw.stable_equities ?? 20,
      stocks_etfs: tw.stocks_etfs ?? 15,
      real_assets: tw.real_assets ?? 5,
      commodities: tw.commodities ?? 10,
    });
  }, [overview, show]);

  const handleStyleChange = (newRisk) => {
    setRisk(newRisk);
    if (PRESETS[newRisk]) setWeights(PRESETS[newRisk]);
  };

  const setW = (key, val) => setWeights((prev) => ({ ...prev, [key]: Number(val) }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    await api("/api/budget/config", {
      method: "PUT",
      body: JSON.stringify({
        risk_profile: risk,
        emergency_reserve_pct: Number(reserve),
        target_weights: weights,
      }),
    });
    onSaved("Diversification mix updated!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Safety Cushion & 6-Pillar Mix" onClose={onClose}>
      <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
        <div className="row g-2">
          <div className="col-7">
            <label className="form-label small fw-semibold">Comfort Style</label>
            <select
              className="form-select"
              value={risk}
              onChange={(e) => handleStyleChange(e.target.value)}
            >
              <option value="conservative">Calm &amp; Stabler Markets</option>
              <option value="balanced">Balanced Mix</option>
              <option value="growth">Long-Term Growth</option>
            </select>
          </div>
          <div className="col-5">
            <label className="form-label small fw-semibold">Safety Cushion (%)</label>
            <input
              type="number"
              min="5"
              max="80"
              step="5"
              className="form-control"
              value={reserve}
              onChange={(e) => setReserve(e.target.value)}
              required
            />
          </div>
        </div>

        <div className="row g-2">
          <div className="col-6">
            <label className="form-label small">Guaranteed Cash (%)</label>
            <input type="number" className="form-control" value={weights.safe_cash} onChange={(e) => setW("safe_cash", e.target.value)} />
          </div>
          <div className="col-6">
            <label className="form-label small">Steady Euro Bonds (%)</label>
            <input type="number" className="form-control" value={weights.bonds_cash} onChange={(e) => setW("bonds_cash", e.target.value)} />
          </div>
          <div className="col-6">
            <label className="form-label small">Calm Defensive Stocks (%)</label>
            <input type="number" className="form-control" value={weights.stable_equities} onChange={(e) => setW("stable_equities", e.target.value)} />
          </div>
          <div className="col-6">
            <label className="form-label small">World &amp; Europe Stocks (%)</label>
            <input type="number" className="form-control" value={weights.stocks_etfs} onChange={(e) => setW("stocks_etfs", e.target.value)} />
          </div>
          <div className="col-6">
            <label className="form-label small">Infrastructure &amp; Property (%)</label>
            <input type="number" className="form-control" value={weights.real_assets} onChange={(e) => setW("real_assets", e.target.value)} />
          </div>
          <div className="col-6">
            <label className="form-label small">Gold &amp; Crisis Shield (%)</label>
            <input type="number" className="form-control" value={weights.commodities} onChange={(e) => setW("commodities", e.target.value)} />
          </div>
        </div>

        <div className="d-flex justify-content-end gap-2 pt-2">
          <button type="button" className="btn btn-light" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-success fw-semibold">
            Save Mix
          </button>
        </div>
      </form>
    </BootstrapModal>
  );
}
