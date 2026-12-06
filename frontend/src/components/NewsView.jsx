import React, { useEffect, useState } from "react";
import { api } from "../api.js";
import { getImpactBadge } from "../utils/format.js";

export default function NewsView({ onOpenScenarioModal, onOpenSourceModal, showToast }) {
  const [items, setItems] = useState([]);
  const [polling, setPolling] = useState(false);
  const [histQuery, setHistQuery] = useState("");
  const [histHits, setHistHits] = useState([]);
  const [searching, setSearching] = useState(false);

  const loadItems = async () => {
    const res = await api("/api/rss/items?limit=25");
    setItems(res.items || []);
  };

  useEffect(() => {
    loadItems().catch(() => {});
  }, []);

  const handlePoll = async () => {
    setPolling(true);
    try {
      const res = await api("/api/rss/poll", { method: "POST" });
      showToast(`Checked news (${res.poll_stats.new_items_inserted} new headlines)`);
      await loadItems();
    } finally {
      setPolling(false);
    }
  };

  const handleSearchHistory = async (e) => {
    e.preventDefault();
    if (!histQuery.trim()) return;
    setSearching(true);
    try {
      const res = await api(
        `/api/search/historical?q=${encodeURIComponent(histQuery)}&max_results=5`
      );
      setHistHits(res.hits || []);
    } finally {
      setSearching(false);
    }
  };

  return (
    <div>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 className="fw-bold mb-1">Market News &amp; Impact</h3>
          <p className="text-secondary small mb-0">
            Stories ranked by how likely they are to affect your Euro investments.
          </p>
        </div>
        <div className="d-flex flex-wrap gap-2">
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onOpenScenarioModal}>
            Test &ldquo;What-If&rdquo; News
          </button>
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onOpenSourceModal}>
            + Add News Source
          </button>
          <button
            type="button"
            disabled={polling}
            onClick={handlePoll}
            className="btn btn-success btn-sm fw-semibold"
          >
            {polling ? "Checking..." : "Check Latest News"}
          </button>
        </div>
      </div>

      <div className="row g-4">
        <div className="col-lg-7">
          <div className="card shadow-sm p-4">
            <h6 className="fw-bold mb-3">Latest Ranked Headlines</h6>
            {items.length === 0 ? (
              <p className="text-secondary small mb-0">
                No news loaded yet. Click <strong>Check Latest News</strong> above.
              </p>
            ) : (
              <div className="list-group list-group-flush">
                {items.map((i) => {
                  const imp = getImpactBadge(i.impact_score);
                  return (
                    <div key={i.guid_hash} className="list-group-item px-0 py-3">
                      <div className="d-flex justify-content-between align-items-center mb-1">
                        <span className={`badge ${imp.cls}`}>{imp.label}</span>
                        <small className="text-secondary">{i.feed_name}</small>
                      </div>
                      <div className="fw-semibold mb-1">
                        {i.link ? (
                          <a href={i.link} target="_blank" rel="noreferrer" className="text-dark text-decoration-none">
                            {i.title} &nearr;
                          </a>
                        ) : (
                          i.title
                        )}
                      </div>
                      <p className="small text-secondary mb-1">{i.summary.slice(0, 220)}</p>
                      <small className="text-success fw-medium">
                        Touches: {(i.affected_symbols || []).join(", ") || "Broad Market"} &mdash;{" "}
                        {i.impact_rationale}
                      </small>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        <div className="col-lg-5">
          <div className="card shadow-sm p-4">
            <h6 className="fw-bold mb-2">Past Market History Lookup</h6>
            <p className="small text-secondary mb-3">
              Search how markets reacted in past similar moments (rate cuts, inflation, crises).
            </p>
            <form className="d-flex gap-2 mb-3" onSubmit={handleSearchHistory}>
              <input
                type="text"
                className="form-control form-control-sm"
                placeholder="e.g. ECB rate cut impact on European stocks"
                value={histQuery}
                onChange={(e) => setHistQuery(e.target.value)}
                required
              />
              <button type="submit" disabled={searching} className="btn btn-dark btn-sm px-3">
                {searching ? "..." : "Search"}
              </button>
            </form>

            <div className="list-group list-group-flush">
              {histHits.map((h, idx) => (
                <div key={idx} className="list-group-item px-0 py-2 small">
                  <div className="fw-semibold">
                    {h.url ? (
                      <a href={h.url} target="_blank" rel="noreferrer">
                        {h.title}
                      </a>
                    ) : (
                      h.title
                    )}
                  </div>
                  <div className="text-secondary">{h.snippet}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
