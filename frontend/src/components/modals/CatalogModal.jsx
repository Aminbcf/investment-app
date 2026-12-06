import React, { useEffect, useState } from "react";
import { api } from "../../api.js";
import { fmtEuro } from "../../utils/format.js";
import BootstrapModal from "./BootstrapModal.jsx";

const FILTERS = [
  { id: "all", label: "All 16" },
  { id: "safe_cash", label: "Guaranteed Cash" },
  { id: "bonds_cash", label: "Euro Bonds" },
  { id: "stable_equities", label: "Calm Stocks" },
  { id: "stocks_etfs", label: "World & Europe" },
  { id: "real_assets", label: "Infrastructure & Property" },
  { id: "commodities", label: "Gold" },
];

export default function CatalogModal({ show, onClose, onSelectOption }) {
  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    if (!show) return;
    api("/api/catalog")
      .then((res) => setItems(res.items || []))
      .catch(() => {});
  }, [show]);

  const visible =
    filter === "all" ? items : items.filter((item) => item.asset_class === filter);

  return (
    <BootstrapModal
      show={show}
      size="modal-lg"
      title="Explore Calm & Diverse Euro Investments"
      onClose={onClose}
    >
      <p className="small text-secondary mb-3">
        Hand-picked options in France across Livret A, Assurance-Vie, PEA, and CTO for stabler,
        well-spread foundations.
      </p>

      <div className="d-flex flex-wrap gap-1 mb-3">
        {FILTERS.map((f) => (
          <button
            key={f.id}
            type="button"
            onClick={() => setFilter(f.id)}
            className={`btn btn-sm rounded-pill ${
              filter === f.id ? "btn-dark" : "btn-outline-secondary"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      <div className="row g-3" style={{ maxHeight: "58vh", overflowY: "auto" }}>
        {visible.map((item) => (
          <div key={item.symbol} className="col-md-6">
            <div className="border rounded-3 p-3 h-100 d-flex flex-column justify-content-between bg-light">
              <div>
                <div className="d-flex justify-content-between align-items-start gap-2 mb-1">
                  <span className="fw-bold small">{item.name}</span>
                  <span className="badge text-bg-white border text-dark">{item.wrapper}</span>
                </div>
                <div className="mb-2">
                  <span className="badge text-bg-success me-2">{item.stability}</span>
                  <small className="text-secondary">
                    {item.symbol} &bull; ~{fmtEuro(item.reference_price_eur)}/unit
                  </small>
                </div>
                <p className="small text-secondary mb-3">{item.plain_summary}</p>
              </div>
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onSelectOption(item);
                }}
                className="btn btn-sm btn-outline-success w-100 fw-semibold"
              >
                + Select This Investment
              </button>
            </div>
          </div>
        ))}
      </div>
    </BootstrapModal>
  );
}
