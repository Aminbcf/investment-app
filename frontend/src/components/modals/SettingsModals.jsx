import React, { useEffect, useState } from "react";
import { api } from "../../api.js";
import BootstrapModal from "./BootstrapModal.jsx";

const Actions = ({ onClose, label }) => (
  <div className="d-flex justify-content-end gap-2 pt-2">
    <button type="button" className="btn btn-light" onClick={onClose}>Cancel</button>
    <button type="submit" className="btn btn-success fw-semibold">{label}</button>
  </div>
);

export function AiSettingsModal({ show, onClose, onSaved }) {
  const [provider, setProvider] = useState("gemini");
  const [gKey, setGKey] = useState("");
  const [gModel, setGModel] = useState("gemini-4-hydrogen");
  const [oKey, setOKey] = useState("");
  const [oModel, setOModel] = useState("openai/gpt-4o-mini");
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!show) return;
    setResult(null);
    api("/api/settings").then((s) => {
      setProvider(s.default_llm_provider || "gemini");
      setGModel(s.gemini_model || "gemini-4-hydrogen");
      setOModel(s.openrouter_model || "openai/gpt-4o-mini");
    }).catch(() => {});
  }, [show]);

  const save = async () => {
    const payload = { default_llm_provider: provider, gemini_model: gModel, openrouter_model: oModel };
    if (gKey.trim()) payload.gemini_api_key = gKey.trim();
    if (oKey.trim()) payload.openrouter_api_key = oKey.trim();
    await api("/api/settings", { method: "PUT", body: JSON.stringify(payload) });
  };

  const submit = async (e) => {
    e.preventDefault();
    await save();
    onSaved("AI settings saved!");
    onClose();
  };

  const test = async (p) => {
    await save();
    const res = await api("/api/llm/test", { method: "POST", body: JSON.stringify({ provider: p }) });
    setResult(res);
  };

  return (
    <BootstrapModal show={show} title="Connect AI" onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <div>
          <label className="form-label small fw-semibold">Preferred service</label>
          <select className="form-select" value={provider} onChange={(e) => setProvider(e.target.value)}>
            <option value="gemini">Google Gemini</option>
            <option value="openrouter">OpenRouter</option>
          </select>
        </div>
        <div>
          <label className="form-label small fw-semibold">Gemini API key</label>
          <input type="password" className="form-control" placeholder="Leave blank to keep saved key" value={gKey} onChange={(e) => setGKey(e.target.value)} />
        </div>
        <div>
          <label className="form-label small fw-semibold">Gemini model</label>
          <input className="form-control" value={gModel} onChange={(e) => setGModel(e.target.value)} />
        </div>
        <div>
          <label className="form-label small fw-semibold">OpenRouter API key</label>
          <input type="password" className="form-control" placeholder="Leave blank to keep saved key" value={oKey} onChange={(e) => setOKey(e.target.value)} />
        </div>
        <div>
          <label className="form-label small fw-semibold">OpenRouter model</label>
          <input className="form-control" value={oModel} onChange={(e) => setOModel(e.target.value)} />
        </div>
        {result && (
          <div className={`small ${result.ok ? "text-success" : "text-danger"}`}>
            {result.ok ? result.reply : result.error}
          </div>
        )}
        <div className="d-flex gap-2">
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => test("gemini")}>Test Gemini</button>
          <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => test("openrouter")}>Test OpenRouter</button>
        </div>
        <Actions onClose={onClose} label="Save" />
      </form>
    </BootstrapModal>
  );
}

export function NotifySettingsModal({ show, onClose, onSaved }) {
  const [f, setF] = useState({ interval: 30, discord: "", slack: "", to: "", host: "smtp.gmail.com", user: "", pass: "" });
  const set = (k) => (e) => setF((p) => ({ ...p, [k]: e.target.value }));

  useEffect(() => {
    if (!show) return;
    api("/api/settings").then((s) => setF((p) => ({
      ...p,
      interval: s.rss_poll_interval_minutes || 30,
      to: s.smtp_to_email || "",
      host: s.smtp_host || "smtp.gmail.com",
      user: s.smtp_username || "",
    }))).catch(() => {});
  }, [show]);

  const submit = async (e) => {
    e.preventDefault();
    const payload = {
      rss_poll_interval_minutes: Number(f.interval || 30),
      smtp_to_email: f.to, smtp_host: f.host, smtp_username: f.user,
    };
    if (f.discord.trim()) payload.discord_webhook_url = f.discord.trim();
    if (f.slack.trim()) payload.slack_webhook_url = f.slack.trim();
    if (f.pass.trim()) payload.smtp_password = f.pass.trim();
    await api("/api/settings", { method: "PUT", body: JSON.stringify(payload) });
    onSaved("Alert settings saved!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Alerts & Background Checks" onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <div>
          <label className="form-label small fw-semibold">Check news every (minutes)</label>
          <input type="number" min="5" max="1440" className="form-control" value={f.interval} onChange={set("interval")} />
        </div>
        <input type="password" className="form-control" placeholder="Discord webhook (optional)" value={f.discord} onChange={set("discord")} />
        <input type="password" className="form-control" placeholder="Slack webhook (optional)" value={f.slack} onChange={set("slack")} />
        <div className="row g-2">
          <div className="col-6"><input className="form-control" placeholder="Email to" value={f.to} onChange={set("to")} /></div>
          <div className="col-6"><input className="form-control" placeholder="SMTP server" value={f.host} onChange={set("host")} /></div>
          <div className="col-6"><input className="form-control" placeholder="SMTP login" value={f.user} onChange={set("user")} /></div>
          <div className="col-6"><input type="password" className="form-control" placeholder="SMTP password" value={f.pass} onChange={set("pass")} /></div>
        </div>
        <Actions onClose={onClose} label="Save" />
      </form>
    </BootstrapModal>
  );
}

export function ScenarioModal({ show, onClose, onDone }) {
  const [title, setTitle] = useState("");
  const [summary, setSummary] = useState("");
  const [category, setCategory] = useState("bonds_cash");

  const submit = async (e) => {
    e.preventDefault();
    const res = await api("/api/rss/simulate", { method: "POST", body: JSON.stringify({ title, summary, category }) });
    setTitle(""); setSummary("");
    onDone(`Estimated ${Math.round(res.item.impact_score * 100)}% chance of affecting your investments`);
    onClose();
  };

  return (
    <BootstrapModal show={show} title={'Test a "What-If" News Event'} onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <input className="form-control" placeholder="Headline, e.g. ECB cuts interest rates" value={title} onChange={(e) => setTitle(e.target.value)} required />
        <textarea className="form-control" rows={3} placeholder="What happened?" value={summary} onChange={(e) => setSummary(e.target.value)} required />
        <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="bonds_cash">Interest rates & economy</option>
          <option value="stocks_etfs">Stock markets</option>
          <option value="commodities">Gold & energy</option>
          <option value="forex_macro">Euro & currencies</option>
        </select>
        <Actions onClose={onClose} label="Test Impact" />
      </form>
    </BootstrapModal>
  );
}

export function NewsSourceModal({ show, onClose, onDone }) {
  const [name, setName] = useState("");
  const [url, setUrl] = useState("");
  const [category, setCategory] = useState("stocks_etfs");

  const submit = async (e) => {
    e.preventDefault();
    await api("/api/rss/feeds", { method: "POST", body: JSON.stringify({ name, url, category }) });
    setName(""); setUrl("");
    onDone("News source added!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Add a News Feed" onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <input className="form-control" placeholder="Name, e.g. Les Echos Bourse" value={name} onChange={(e) => setName(e.target.value)} required />
        <input className="form-control" placeholder="https://..." value={url} onChange={(e) => setUrl(e.target.value)} required />
        <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="stocks_etfs">Stock markets</option>
          <option value="bonds_cash">Economy & central banks</option>
          <option value="commodities">Gold & energy</option>
          <option value="forex_macro">Euro & currencies</option>
        </select>
        <Actions onClose={onClose} label="Add" />
      </form>
    </BootstrapModal>
  );
}

export function AddRuleModal({ show, onClose, onDone }) {
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("instruction");
  const [content, setContent] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    await api("/api/vector-db/documents", { method: "POST", body: JSON.stringify({ title, category, content }) });
    setTitle(""); setContent("");
    onDone("Saved to your coach's memory!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Add a Rule or Note" onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <input className="form-control" placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} required />
        <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="instruction">My personal rule (coach must follow)</option>
          <option value="knowledge">Guide / note</option>
        </select>
        <textarea className="form-control" rows={4} placeholder="Write in plain words" value={content} onChange={(e) => setContent(e.target.value)} required />
        <Actions onClose={onClose} label="Save" />
      </form>
    </BootstrapModal>
  );
}

export function UploadGuideModal({ show, onClose, onDone }) {
  const [file, setFile] = useState(null);
  const [category, setCategory] = useState("knowledge");

  const submit = async (e) => {
    e.preventDefault();
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("category", category);
    await api("/api/vector-db/upload", { method: "POST", body: fd });
    setFile(null);
    onDone("Note uploaded!");
    onClose();
  };

  return (
    <BootstrapModal show={show} title="Upload a Note" onClose={onClose}>
      <form onSubmit={submit} className="d-flex flex-column gap-3">
        <input type="file" accept=".txt,.md" className="form-control" onChange={(e) => setFile(e.target.files[0])} required />
        <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="knowledge">Guide / note</option>
          <option value="instruction">My personal rule</option>
        </select>
        <Actions onClose={onClose} label="Upload" />
      </form>
    </BootstrapModal>
  );
}
