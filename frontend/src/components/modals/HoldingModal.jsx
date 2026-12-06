import React, { useEffect, useState } from "react";
import { api } from "../../api.js";
import BootstrapModal from "./BootstrapModal.jsx";

export default function HoldingModal({
  show,
  onClose,
  prefill,
  onOpenCatalog,
  onSaved,
}) {
  const [symbol, setSymbol] = useState("");
  const [name, setName] = useState("");
  const [wrapper, setWrapper] = useState("PEA");
  const [assetClass, setAssetClass] = useState("stable_equities");
  const [quantity, setQuantity] = useState("");
  const [avgCost, setAvgCost] = useState("");
  const [currentPrice, setCurrentPrice] = useState("");

  useEffect(() => {
    if (!show) return;
    if (prefill) {
      setSymbol(prefill.symbol || "");
      setName(prefill.name || "");
      setWrapper(prefill.wrapper || "PEA");
      setAssetClass(prefill.asset_class || "stable_equities");
      setAvgCost(prefill.reference_price_eur ? String(prefill.reference_price_eur) : "");
      setQuantity("");
      setCurrentPrice("");
    }
  }, [show, prefill]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await api("/api/portfolio/holdings", {
      method: "POST",
      body: JSON.stringify({
        symbol,
        name,
        wrapper,
        asset_class: assetClass,
        quantity: Number(quantity),
        avg_cost: Number(avgCost),
        current_price: currentPrice.trim() ? Number(currentPrice) : null,
        currency: "EUR",
      }),
    });
    onSaved("Investment saved!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Add or Update Investment" onClose={onClose}>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <small className="text-secondary">Not sure which code to enter?</small>
        <button
          type="button"
          className="btn btn-sm btn-outline-primary"
          onClick={() => {
            onClose();
            onOpenCatalog();
          }}
        >
          Browse 16 Stable Options &rarr;
        </button>
      </div>

      <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
        <div className="row g-2">
          <div className="col-6">
            <label className="form-label small fw-semibold">Code / Ticker</label>
            <input
              type="text"
              className="form-control"
              placeholder="e.g. HLT.PA or LIVRET-A"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              required
            />
          </div>
          <div className="col-6">
            <label className="form-label small fw-semibold">French Account</label>
            <select
              className="form-select"
              value={wrapper}
              onChange={(e) => setWrapper(e.target.value)}
            >
              <option value="Livret A / LDDS">Livret A / LDDS</option>
              <option value="Assurance-Vie">Assurance-Vie</option>
              <option value="PEA">PEA</option>
              <option value="CTO">CTO (Compte-Titres)</option>
            </select>
          </div>
        </div>

        <div>
          <label className="form-label small fw-semibold">Friendly Name</label>
          <input
            type="text"
            className="form-control"
            placeholder="e.g. Amundi Europe Healthcare ETF"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>

        <div>
          <label className="form-label small fw-semibold">Category</label>
          <select
            className="form-select"
            value={assetClass}
            onChange={(e) => setAssetClass(e.target.value)}
          >
            <option value="safe_cash">Safe &amp; Guaranteed Cash</option>
            <option value="bonds_cash">Steady Euro Bonds</option>
            <option value="stable_equities">Calm Defensive Stocks</option>
            <option value="stocks_etfs">World &amp; Europe Stock Baskets</option>
            <option value="real_assets">Infrastructure &amp; Property</option>
            <option value="commodities">Gold &amp; Crisis Shield</option>
          </select>
        </div>

        <div className="row g-2">
          <div className="col-6">
            <label className="form-label small fw-semibold">Units Owned</label>
            <input
              type="number"
              step="any"
              min="0"
              className="form-control"
              value={quantity}
              onChange={(e) => setQuantity(e.target.value)}
              required
            />
          </div>
          <div className="col-6">
            <label className="form-label small fw-semibold">Purchase Price (&euro;)</label>
            <input
              type="number"
              step="any"
              min="0"
              className="form-control"
              value={avgCost}
              onChange={(e) => setAvgCost(e.target.value)}
              required
            />
          </div>
        </div>

        <div>
          <label className="form-label small fw-semibold">Current Price (&euro;, optional)</label>
          <input
            type="number"
            step="any"
            className="form-control"
            placeholder="Leave blank to fetch live price automatically"
            value={currentPrice}
            onChange={(e) => setCurrentPrice(e.target.value)}
          />
        </div>

        <div className="d-flex justify-content-end gap-2 pt-2">
          <button type="button" className="btn btn-light" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-success fw-semibold">
            Save Investment
          </button>
        </div>
      </form>
    </BootstrapModal>
  );
}
