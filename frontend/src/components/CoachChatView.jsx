import React, { useEffect, useRef, useState } from "react";
import { api } from "../api.js";

const STARTERS = [
  "I am investing for the first time and want calmer, stabler markets. What options should I start with?",
  "What is the best way to proceed with my budget this month?",
  "Are we gaining enough to reinvest profits right now, or should we hold?",
  "Explain my current investments and risk in simple terms.",
  "How do PEA, Assurance-Vie, CTO, and Livret A work together in France?",
];

export default function CoachChatView() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const feedRef = useRef(null);

  const loadMessages = async () => {
    const res = await api("/api/chat/messages?limit=50");
    setMessages(res.messages || []);
  };

  useEffect(() => {
    loadMessages().catch(() => {});
  }, []);

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight;
    }
  }, [messages, sending]);

  const sendQuestion = async (text) => {
    const q = text.trim();
    if (!q || sending) return;
    setSending(true);
    setInput("");
    setMessages((prev) => [...prev, { id: `tmp-${Date.now()}`, role: "user", content: q }]);
    try {
      await api("/api/chat/ask", {
        method: "POST",
        body: JSON.stringify({ message: q }),
      });
      await loadMessages();
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { id: `err-${Date.now()}`, role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleClear = async () => {
    await api("/api/chat/messages", { method: "DELETE" });
    setMessages([]);
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <div>
          <h3 className="fw-bold mb-1">Ask Your Investment Coach</h3>
          <p className="text-secondary small mb-0">
            Has full context of your Euro portfolio, monthly gain/hold plan, news, and French guides.
          </p>
        </div>
        <button type="button" className="btn btn-outline-secondary btn-sm" onClick={handleClear}>
          Clear Chat
        </button>
      </div>

      <div className="card shadow-sm">
        {/* Starter Chips */}
        <div className="card-header bg-white py-3 d-flex flex-wrap gap-2">
          {STARTERS.map((q) => (
            <button
              key={q}
              type="button"
              disabled={sending}
              onClick={() => sendQuestion(q)}
              className="btn btn-outline-secondary btn-sm rounded-pill"
            >
              {q.length > 48 ? `${q.slice(0, 46)}...` : q}
            </button>
          ))}
        </div>

        {/* Messages */}
        <div ref={feedRef} className="card-body chat-box d-flex flex-column gap-3 bg-light">
          {messages.length === 0 && !sending && (
            <div className="chat-msg bg-white border rounded-3 p-3 align-self-start shadow-sm small">
              <strong>Bonjour!</strong> I am your personal Euro Investment Coach. Click any question
              above or ask me anything in plain everyday words!
            </div>
          )}

          {messages.map((m) => (
            <div
              key={m.id}
              className={`chat-msg rounded-3 p-3 small shadow-sm ${
                m.role === "user"
                  ? "bg-dark text-white align-self-end"
                  : "bg-white border text-dark align-self-start"
              }`}
            >
              {m.content}
            </div>
          ))}

          {sending && (
            <div className="chat-msg bg-white border rounded-3 p-3 small text-secondary align-self-start">
              Reviewing your portfolio, monthly Euro plan, and news...
            </div>
          )}
        </div>

        {/* Input */}
        <div className="card-footer bg-white py-3">
          <form
            className="d-flex gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              sendQuestion(input);
            }}
          >
            <input
              type="text"
              className="form-control"
              placeholder="Ask anything about your monthly plan, PEA, ETFs, or stabler investments..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              required
            />
            <button type="submit" disabled={sending} className="btn btn-success px-4 fw-semibold">
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
