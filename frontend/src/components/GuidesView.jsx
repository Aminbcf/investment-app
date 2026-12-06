import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function GuidesView({ onOpenAddRuleModal, onOpenUploadModal, showToast }) {
  const [docs, setDocs] = useState([]);

  const loadDocs = async () => {
    const res = await api("/api/vector-db/documents");
    setDocs(res.documents || []);
  };

  useEffect(() => {
    loadDocs().catch(() => {});
  }, []);

  const handleDelete = async (docId) => {
    await api(`/api/vector-db/documents/${encodeURIComponent(docId)}`, {
      method: "DELETE",
    });
    showToast("Removed rule/guide");
    loadDocs();
  };

  return (
    <div>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 className="fw-bold mb-1">My Rules &amp; Plain-Language Guides</h3>
          <p className="text-secondary small mb-0">
            Stored locally and used automatically by your Monthly Plan and Coach Chat.
          </p>
        </div>
        <div className="d-flex gap-2">
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onOpenUploadModal}>
            Upload File (.txt / .md)
          </button>
          <button type="button" className="btn btn-success btn-sm fw-semibold" onClick={onOpenAddRuleModal}>
            + Add Rule or Note
          </button>
        </div>
      </div>

      <div className="card shadow-sm p-4">
        <div className="list-group list-group-flush">
          {docs.map((d) => (
            <div key={d.doc_id} className="list-group-item px-0 py-3">
              <div className="d-flex justify-content-between align-items-center mb-1">
                <div>
                  <span
                    className={`badge me-2 ${
                      d.category === "instruction" ? "text-bg-success" : "text-bg-primary"
                    }`}
                  >
                    {d.category === "instruction" ? "Personal Rule" : "Guide"}
                  </span>
                  <span className="fw-bold">{d.title}</span>
                </div>
                <button
                  type="button"
                  onClick={() => handleDelete(d.doc_id)}
                  className="btn btn-sm btn-outline-danger"
                >
                  Delete
                </button>
              </div>
              <div className="small text-secondary" style={{ whiteSpace: "pre-line" }}>
                {d.content}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
