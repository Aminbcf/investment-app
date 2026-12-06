import React from "react";
import {
  CATEGORY_LABELS,
  SLEEVE_LABELS,
  fmtEuro,
  getImpactBadge,
  getTimingBadge,
} from "../utils/format.js";

export default function MonthlyPlanView({
  overview,
  runningPlan,
  onRunPlan,
  onOpenBudgetModal,
  onOpenCatalogModal,
  onOpenRiskModal,
  onGoToChat,
}) {
  if (!overview) {
    return <div className="text-secondary py-5 text-center">Loading your Euro plan...</div>;
  }

  const p = overview.portfolio;
  const bp = overview.budget_plan;
  const cur = p.currency || "EUR";
  const isFresh = bp.stance === "FIRST_START";
  const isHold = bp.stance === "HOLD_PROTECT";

  const alertClass = isFresh
    ? "alert-primary"
    : isHold
    ? "alert-warning"
    : "alert-success";

  const bannerHeading = isFresh
    ? "Fresh First-Time Start — Building Your Calm Foundation"
    : isHold
    ? "Hold & Protect Mode — Keeping Your Savings Safe"
    : `Profit Reinvestment Active (+${fmtEuro(bp.reinvested_gain_amount, cur)} added from gains)`;

  const pnl = p.total_unrealized_pnl;
  const pnlSign = pnl >= 0 ? "+" : "";

  return (
    <div>
      {/* Header */}
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 className="fw-bold mb-1">My Monthly Plan ({bp.month_key || "This Month"})</h3>
          <p className="text-secondary mb-0 small">
            Simple, calm Euro guidance based on your budget, monthly gains, and today&apos;s news.
          </p>
        </div>
        <div className="d-flex flex-wrap gap-2">
          <button type="button" className="btn btn-outline-dark btn-sm px-3" onClick={onOpenCatalogModal}>
            Explore Stable Options
          </button>
          <button type="button" className="btn btn-outline-dark btn-sm px-3" onClick={onOpenBudgetModal}>
            Set Monthly Budget (&euro;)
          </button>
          <button
            type="button"
            className="btn btn-success btn-sm px-3 fw-semibold"
            disabled={runningPlan}
            onClick={onRunPlan}
          >
            {runningPlan ? "Updating..." : "Refresh Advice & News"}
          </button>
        </div>
      </div>

      {/* Stance Alert Banner */}
      <div className={`alert ${alertClass} border-0 shadow-sm rounded-3 d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4`}>
        <div style={{ maxWidth: "780px" }}>
          <div className="fw-bold mb-1">{bannerHeading}</div>
          <div className="small mb-0">{bp.stance_explanation}</div>
        </div>
        <button type="button" className="btn btn-sm btn-light border" onClick={onOpenBudgetModal}>
          Edit Rule
        </button>
      </div>

      {/* 3 Minimalist Summary Cards */}
      <div className="row g-3 mb-4">
        <div className="col-md-4">
          <div className="card shadow-sm h-100 p-3">
            <div className="text-secondary small fw-medium mb-1">My Total Investments</div>
            <div className="fs-3 fw-bold">{fmtEuro(p.total_market_value, cur)}</div>
            <div className="small mt-1">
              {p.is_empty ? (
                <span className="text-primary fw-medium">Starting clean at 0,00 &euro;</span>
              ) : (
                <span className={pnl >= 0 ? "text-success fw-semibold" : "text-danger fw-semibold"}>
                  {pnlSign}
                  {fmtEuro(pnl, cur)} ({pnlSign}
                  {p.total_unrealized_pnl_pct}%)
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card shadow-sm h-100 p-3">
            <div className="text-secondary small fw-medium mb-1">Money to Place This Month</div>
            <div className="fs-3 fw-bold">{fmtEuro(bp.total_budget, cur)}</div>
            <div className="text-secondary small mt-1">
              {bp.reinvested_gain_amount > 0
                ? `${fmtEuro(bp.base_monthly_budget, cur)} base + ${fmtEuro(bp.reinvested_gain_amount, cur)} from gains`
                : `${fmtEuro(bp.base_monthly_budget, cur)} base monthly budget`}
            </div>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card shadow-sm h-100 p-3">
            <div className="text-secondary small fw-medium mb-1">Safety Cushion Set Aside</div>
            <div className="fs-3 fw-bold">{fmtEuro(bp.reserve_amount, cur)}</div>
            <div className="text-secondary small mt-1">
              {bp.reserve_pct}% kept safe in Livret A / Euro Cash
            </div>
          </div>
        </div>
      </div>

      {/* Main Two Columns */}
      <div className="row g-4">
        {/* Left: Recommended Steps */}
        <div className="col-lg-7">
          <div className="card shadow-sm p-4">
            <div className="d-flex justify-content-between align-items-center mb-3">
              <div>
                <h5 className="fw-bold mb-0">Recommended Steps</h5>
                <small className="text-secondary">Where and when to place your Euros</small>
              </div>
              <button type="button" className="btn btn-outline-primary btn-sm" onClick={onGoToChat}>
                Ask Coach About Plan
              </button>
            </div>

            <div className="d-flex flex-column gap-3">
              {(bp.allocations || []).map((item, idx) => {
                const timing = getTimingBadge(item.timing_signal);
                return (
                  <div key={`${item.symbol}-${idx}`} className="border rounded-3 p-3 bg-light">
                    <div className="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2">
                      <div>
                        <span className="fw-bold">{item.name}</span>
                        <span className="badge text-bg-light border ms-2">
                          {item.wrapper} &bull; {item.symbol}
                        </span>
                      </div>
                      <span className="fs-5 fw-bold text-success">
                        {fmtEuro(item.allocated_amount, cur)}
                      </span>
                    </div>

                    <div className="d-flex flex-wrap gap-2 mb-2">
                      <span className="badge text-bg-secondary">
                        {SLEEVE_LABELS[item.sleeve] || item.sleeve}
                      </span>
                      <span className={`badge ${timing.cls}`}>{timing.label}</span>
                    </div>

                    <div className="small text-secondary">
                      <div>
                        <strong>When:</strong> {item.optimal_window}
                      </div>
                      {item.tranche_2_staged > 0 && (
                        <div>
                          <strong>2-step split:</strong> {fmtEuro(item.tranche_1_now, cur)} now, then{" "}
                          {fmtEuro(item.tranche_2_staged, cur)} in ~2 weeks.
                        </div>
                      )}
                      <div>
                        <strong>Why:</strong> {item.rationale}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right: Mix + Top News */}
        <div className="col-lg-5 d-flex flex-column gap-4">
          <div className="card shadow-sm p-4">
            <div className="d-flex justify-content-between align-items-center mb-3">
              <h6 className="fw-bold mb-0">Target Diversification Mix</h6>
              <button type="button" className="btn btn-sm btn-outline-secondary" onClick={onOpenRiskModal}>
                Adjust Mix
              </button>
            </div>

            <div className="d-flex flex-column gap-3">
              {(p.asset_class_breakdown || []).map((b) => (
                <div key={b.asset_class}>
                  <div className="d-flex justify-content-between small mb-1">
                    <span className="fw-medium">
                      {CATEGORY_LABELS[b.asset_class] || b.asset_class}
                    </span>
                    <span className="text-secondary">
                      {b.actual_pct}% now / Goal {b.target_pct}%
                    </span>
                  </div>
                  <div className="progress" style={{ height: "7px" }}>
                    <div
                      className="progress-bar bg-success"
                      style={{ width: `${Math.min(100, Math.max(b.actual_pct || b.target_pct, 4))}%`, opacity: p.is_empty ? 0.45 : 1 }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card shadow-sm p-4">
            <h6 className="fw-bold mb-3">Top Market News</h6>
            {!(overview.priority_rss || []).length ? (
              <p className="small text-secondary mb-0">
                Click <strong>Refresh Advice &amp; News</strong> above to scan today&apos;s headlines.
              </p>
            ) : (
              <div className="list-group list-group-flush">
                {overview.priority_rss.slice(0, 4).map((item) => {
                  const imp = getImpactBadge(item.impact_score);
                  return (
                    <div key={item.guid_hash} className="list-group-item px-0 py-2 bg-transparent">
                      <span className={`badge ${imp.cls} mb-1`}>{imp.label}</span>
                      <div className="small fw-semibold">{item.title}</div>
                      <div className="text-secondary" style={{ fontSize: "12px" }}>
                        {item.impact_rationale}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
