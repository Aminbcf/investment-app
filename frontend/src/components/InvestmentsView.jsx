import React from "react";
import { CATEGORY_LABELS, fmtEuro } from "../utils/format.js";

export default function InvestmentsView({
  portfolio,
  onRefreshPrices,
  onRemoveHolding,
  onOpenAddModal,
  onOpenCatalogModal,
}) {
  if (!portfolio) return null;
  const cur = portfolio.currency || "EUR";
  const holdings = portfolio.holdings || [];

  return (
    <div>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 className="fw-bold mb-1">My Investments (&euro;)</h3>
          <p className="text-secondary small mb-0">
            All your Livret A, Assurance-Vie, PEA, and CTO positions in one clean table.
          </p>
        </div>
        <div className="d-flex flex-wrap gap-2">
          <button type="button" className="btn btn-outline-dark btn-sm" onClick={onOpenCatalogModal}>
            Explore 16 Stable Options
          </button>
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onRefreshPrices}>
            Update Prices
          </button>
          <button type="button" className="btn btn-success btn-sm fw-semibold" onClick={onOpenAddModal}>
            + Add Investment
          </button>
        </div>
      </div>

      <div className="card shadow-sm">
        <div className="table-responsive">
          <table className="table table-hover align-middle mb-0">
            <thead className="table-light">
              <tr>
                <th className="ps-4">Investment</th>
                <th>Account</th>
                <th>Category</th>
                <th>Units</th>
                <th>Bought At</th>
                <th>Price</th>
                <th>Total Value</th>
                <th>Gain / Loss</th>
                <th className="pe-4 text-end">Action</th>
              </tr>
            </thead>
            <tbody>
              {holdings.length === 0 ? (
                <tr>
                  <td colSpan={9} className="text-center py-5 text-secondary">
                    <div className="fw-semibold text-dark mb-1">
                      You are starting with a clean 0,00 &euro; slate!
                    </div>
                    <div className="small">
                      Click <strong>Explore 16 Stable Options</strong> or{" "}
                      <strong>+ Add Investment</strong> when you make your first deposit.
                    </div>
                  </td>
                </tr>
              ) : (
                holdings.map((h) => (
                  <tr key={h.symbol}>
                    <td className="ps-4">
                      <div className="fw-semibold">{h.name}</div>
                      <small className="text-secondary">{h.symbol}</small>
                    </td>
                    <td>
                      <span className="badge text-bg-light border">{h.wrapper || "PEA"}</span>
                    </td>
                    <td className="small text-secondary">
                      {CATEGORY_LABELS[h.asset_class] || h.asset_class}
                    </td>
                    <td>{h.quantity}</td>
                    <td>{fmtEuro(h.avg_cost, cur)}</td>
                    <td>{fmtEuro(h.current_price, cur)}</td>
                    <td className="fw-bold">{fmtEuro(h.market_value, cur)}</td>
                    <td className={h.unrealized_pnl >= 0 ? "text-success fw-semibold" : "text-danger fw-semibold"}>
                      {h.unrealized_pnl >= 0 ? "+" : ""}
                      {fmtEuro(h.unrealized_pnl, cur)} ({h.unrealized_pnl >= 0 ? "+" : ""}
                      {h.unrealized_pnl_pct}%)
                    </td>
                    <td className="pe-4 text-end">
                      <button
                        type="button"
                        onClick={() => onRemoveHolding(h.symbol)}
                        className="btn btn-sm btn-outline-danger"
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
