export function fmtEuro(value, currency = "EUR") {
  const num = Number(value || 0);
  const formatted = num.toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  return currency === "EUR" ? `${formatted} €` : `${formatted} ${currency}`;
}

export const CATEGORY_LABELS = {
  safe_cash: "Safe & Guaranteed Cash",
  bonds_cash: "Steady Euro Bonds",
  stable_equities: "Calm Defensive Stocks",
  stocks_etfs: "World & Europe Stock Baskets",
  real_assets: "Infrastructure & Property",
  commodities: "Gold & Crisis Shield",
  forex_macro: "Currencies",
  all: "All Categories",
};

export const SLEEVE_LABELS = {
  reserve: "Safety Cushion",
  core_rebalance: "Long-Term Core",
  tactical_catalyst: "Opportunity",
};

export function getTimingBadge(signal) {
  const s = String(signal || "").toUpperCase();
  if (s === "BUY_NOW" || s === "BUY") {
    return { label: "Good time to invest now", cls: "text-bg-success" };
  }
  if (s === "DCA_TRANCHES" || s === "ACCUMULATE_DCA") {
    return { label: "Invest gradually in 2 steps", cls: "text-bg-primary" };
  }
  if (s === "HOLD") {
    return { label: "Hold steady & protect", cls: "text-bg-warning" };
  }
  if (s === "WAIT_FOR_PULLBACK") {
    return { label: "Wait a few days for a dip", cls: "text-bg-warning" };
  }
  return { label: s || "Review", cls: "text-bg-secondary" };
}

export function getImpactBadge(score) {
  const pct = Math.round(Number(score || 0) * 100);
  if (pct >= 65) return { label: `High impact (${pct}%)`, cls: "text-bg-success" };
  if (pct >= 40) return { label: `Medium impact (${pct}%)`, cls: "text-bg-warning" };
  return { label: `Low impact (${pct}%)`, cls: "text-bg-secondary" };
}
