import React, { useEffect } from "react";

export default function BootstrapModal({ show, title, onClose, size = "", children }) {
  useEffect(() => {
    if (!show) return;
    const handleKey = (e) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [show, onClose]);

  if (!show) return null;

  return (
    <div
      className="modal-backdrop-custom d-flex align-items-center justify-content-center"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className={`modal-dialog w-100 m-0 ${size}`} style={{ maxWidth: size === "modal-lg" ? "820px" : "520px" }}>
        <div className="modal-content shadow border-0 rounded-4">
          <div className="modal-header border-bottom-0 pb-1 pt-3 px-4">
            <h5 className="modal-title fw-bold">{title}</h5>
            <button type="button" className="btn-close" aria-label="Close" onClick={onClose} />
          </div>
          <div className="modal-body px-4 pb-4 pt-2">{children}</div>
        </div>
      </div>
    </div>
  );
}
