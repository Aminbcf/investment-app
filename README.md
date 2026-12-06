# Euro Coach — Personal AI Investment Assistant (France / €)

A calm, plain-language personal investment assistant designed for everyday investors in **France (`€`)**. It automatically checks market news, compares what is happening with past market history, remembers your personal rules and French investing guides (**PEA, Assurance-Vie, CTO, Livret A**), plans your **monthly Euro budget**, and includes a **full-context Coach Chat** where you can ask anything.

---

## Key Features

1. **Start Fresh at `0,00 €` (First-Time Investor Mode)**
   - Click **Start Fresh (`0 €`)** anytime to clear all demo holdings, alerts, runs, and chat history, pick your real starting monthly Euro budget, and build from a clean slate while keeping your French investing guides.
2. **16 Curated Options Across 6 Stabler Diversification Pillars (`€`)**
   - **Safe & Guaranteed Cash**: `LIVRET-A` (tax-free French state savings), `FONDS-EURO` (capital-guaranteed Assurance-Vie), `CSH2.PA` (Euro overnight rate in PEA).
   - **Steady Euro Bonds**: `MTA.PA` (1–3Y short Euro state bonds), `MTH.PA` (7–10Y Euro state bonds), `IEAC.AS` (investment-grade Euro corporate bonds).
   - **Calm & Defensive Stocks**: `EUN0.DE` (World Minimum Volatility), `SEL.PA` (Euro Dividend 30 PEA), `HLT.PA` (European Healthcare PEA), `WAT.PA` (Global Water Utilities PEA).
   - **Broad Europe & World Baskets**: `MEUD.PA` (Stoxx Europe 600 PEA), `CW8.PA` (MSCI World PEA), `ESE.PA` (S&P 500 PEA ~27 €/unit).
   - **Infrastructure & Property**: `IQQI.DE` (Global Infrastructure), `PMEH.PA` (European Real Estate PEA).
   - **Crisis & Inflation Shield**: `4GLD.DE` (Physical Gold in `€`).
2. **Monthly Budget + Gain Reinvestment vs. Hold & Protect**
   - Set your **Base Monthly Budget (`€`)** each month via a quick popup window.
   - **When your investments are in profit (`> 0 €`)**: Automatically adds a configurable slice of your gains (e.g., `25%`) to this month's budget while keeping the rest of your profit protected.
   - **When your investments are down (`<= 0 €`)**: Automatically pauses gain reinvestment (`0 €` added) and activates **Hold & Protect Mode** — keeping existing investments calm without panic-selling and parking at least `60%` of new cash safely in Euro Cash / Livret A.
3. **Ask My Coach (Full-Context Chat)**
   - Ask *"What is the best way to proceed this month?"*, *"Should I reinvest gains or hold?"*, or *"How does a PEA work compared to Assurance-Vie?"*
   - The Coach sees your **entire live app state** (holdings, profit/loss, monthly plan, today's news, and your saved guides/rules).
4. **Simple, Beginner-Friendly Interface**
   - Plain everyday terms instead of intimidating financial jargon.
   - Clean **popup modal windows** (`Set Monthly Budget`, `+ Add Investment` with 1-click France presets, `+ Add Personal Rule`, `Connect AI`) instead of cluttered walls of forms.
   - **Automatic live refreshing** every 30 seconds (plus background periodic news & price checks).
5. **Extensible `BaseLLM` Architecture**
   - `BaseLLM` ([base.py](src/investment_agent/llm/base.py)) inherited by `GeminiLLM` ([gemini.py](src/investment_agent/llm/gemini.py) using Google's `google-genai` Interactions API & `gemini-4-hydrogen`) and `OpenRouterLLM` ([openrouter.py](src/investment_agent/llm/openrouter.py)), plus `ResilientRouterLLM` failover.

---

## Quick Start

### 1. Start the Web App + Background Assistant
```powershell
uv run invest-agent serve
```
Then open **http://127.0.0.1:8000** in your browser.

### 2. Connect Your AI Key & Optional Alerts
Click **Alerts & Settings → Connect AI (Gemini / OpenRouter)** inside the app (or copy `.env.example` to `.env`) to enter your `GEMINI_API_KEY` or `OPENROUTER_API_KEY`, plus optional Email / Discord / Slack alerts.

### 3. Run Tests
```powershell
uv run pytest -v
```
