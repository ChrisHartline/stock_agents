# Stock Agents — Design Specification

**Version:** 0.1  
**Date:** 2027-01-01  
**Repo:** https://github.com/ChrisHartline/stock_agents

## User Story

As a user (or Grok Bot), I provide one or more stock tickers. The system runs parallel analysis agents (fundamental, technical, and alpha-factor), then an evaluator synthesizes the results, highlighting areas of convergence and divergence. The human makes the final decision; the system does not issue buy/sell/hold recommendations.

This pattern is intended as a reusable enterprise workflow template (e.g., for Accenture-style agentic work) and as a companion to other Abby tools.

## High-Level Architecture

```
User / Grok Bot
       ↓
  Dispatcher (code)
       ↓
  ┌────────────────────────────┐
  │ Parallel Agents          │
  │ • Fundamental          │
  │ • Technical            │
  │ • Alpha Factor (optional)│
  └────────────────────────────┘
       ↓
  Evaluator (reporter)
       ↓
  Structured JSON + narrative flags
       ↓
  Human / Downstream (Abby, Notion, etc.)
```

### Code vs Knowledge Base

- **Code (schemas, dispatch, orchestration, Alpha Vantage clients):** Deterministic, version-controlled, shared JSON schemas, rate-limit handling, data freshness checks.
- **Knowledge base (research, heuristics, scoring rationale, decay rules):** Prompt fragments, research notes, and evaluation criteria that agents use. Updated independently of code.

## Data Source

Primary: **Alpha Vantage**
- Fundamentals: `OVERVIEW`, `INCOME_STATEMENT`, `BALANCE_SHEET`, `CASH_FLOW`, `EARNINGS`
- Technicals: `TIME_SERIES_DAILY_ADJUSTED`, plus indicator endpoints (`RSI`, `SMA`, `EMA`, `MACD`, `ATR`, etc.)
- Optional: news/sentiment for later enrichment

API key via environment variable. Free tier is rate-limited; design for caching and batch-friendly calls. Grok Bots can handle scheduled refresh and decay monitoring.

## Shared Principles

- Semi-quantitative schemas: quantitative fields + 0–5 scales with short justification text.
- Horizon tagging: each field carries a `horizon` (e.g., `quarterly`, `ttm`, `daily`, `medium_term`).
- Structured JSON output from every agent (validated against shared schema).
- No recommendations. Evaluator only reports alignment, divergence, and data quality notes.
- Support single ticker or batch. Parallel execution where possible.

## Agent Schemas

### Fundamental Analysis Agent

| Field              | Type          | Scale / Notes                  | Source (Alpha Vantage)          | Cadence     |
|--------------------|---------------|--------------------------------|---------------------------------|-------------|
| roe                | float         | %                              | OVERVIEW / computed             | quarterly   |
| fcf_yield          | float         | %                              | CASH_FLOW + market cap          | quarterly   |
| debt_to_equity     | float         | ratio                          | BALANCE_SHEET                   | quarterly   |
| revenue_growth     | float         | YoY %                          | INCOME_STATEMENT                | quarterly   |
| margin_trend       | enum / 0-5    | improving / stable / declining + score | INCOME_STATEMENT         | quarterly   |
| ceo_tenure         | int           | years                          | OVERVIEW (if available) or external | annual   |
| moat               | int + text    | 0–5 + justification          | heuristic / knowledge base      | annual      |

Output shape (example):
```json
{
  "ticker": "AAPL",
  "agent": "fundamental",
  "as_of": "2027-01-01",
  "fields": {
    "roe": { "value": 0.147, "horizon": "ttm", "source": "computed" },
    "moat": { "score": 4, "justification": "Strong brand + ecosystem lock-in", "horizon": "annual" }
  },
  "data_quality": "complete"
}
```

### Technical Analysis Agent

| Field                 | Type          | Scale / Notes                     | Source                          | Cadence |
|-----------------------|---------------|-----------------------------------|---------------------------------|---------|
| trend                 | enum / 0-5    | up / sideways / down + score      | SMA/EMA crossovers              | daily   |
| momentum              | float / 0-5   | RSI / MACD derived                | RSI, MACD                       | daily   |
| rsi                   | float         | 0–100                          | RSI                             | daily   |
| volatility            | float         | ATR or stdev %                    | ATR / daily returns             | daily   |
| volume_confirmation   | 0-5 + text    | volume supporting price move      | TIME_SERIES volume              | daily   |
| support_proximity     | float / text  | distance to nearest support       | computed from recent lows       | daily   |
| persistence           | 0-5           | how long current regime has held  | lookback of trend/momentum      | daily   |

### Alpha Factor Agent (Third Ensemble Leg)

Numerical alpha factors (inspired by Qlib-style Alpha158/360 feature sets or simple custom factors). Treated as an additional signal leg, not a recommendation.

- Examples: short-term reversal, momentum, volume-price, volatility-adjusted returns.
- Output: vector of factor values + decay note (how quickly the factor signal historically fades).
- Grok Bot can monitor factor decay over time and flag when a factor becomes stale for a given ticker.

## Evaluator Contract

The evaluator receives the JSON outputs from the active agents and produces:

1. **Alignment summary** — where agents agree (e.g., strong fundamentals + constructive technicals).
2. **Divergence flags** — explicit call-outs when signals oppose (research note: Avramov et al. work shows fundamental and technical signals can diverge; ~1/3 opposition rates appear in some studies of recommendations).
3. **Data quality / freshness notes**.
4. **Horizon mismatches** (e.g., quarterly fundamental vs daily technical).
5. **No action recommendation.** Narrative ends with: "Human decision required."

Output is both structured JSON (for downstream) and a short human-readable report.

## Grok Bot Integration

- Scheduled data collection / refresh jobs.
- Factor decay monitoring.
- Optional nightly or on-demand batch runs for a watchlist.
- Memory of prior evaluations for trend-of-analysis (not just snapshot).

## Open Items / Next Steps

- [ ] User review of this design document.
- [ ] Create `fundamental-analysis-agent` branch and implement the fundamental agent (Alpha Vantage client + schema validation + JSON output).
- [ ] Shared schema definitions (Pydantic or JSON Schema) in code.
- [ ] Technical agent implementation.
- [ ] Evaluator implementation.
- [ ] Alpha factor leg (can start simple).
- [ ] Rate-limit and caching strategy for Alpha Vantage free tier.
- [ ] Example runs and fixtures.

## References

- Alpha Vantage documentation: https://www.alphavantage.co/documentation/
- Avramov, Kaplanski, Subrahmanyam and related work on fundamental vs technical signal predictability and divergence.
- Qlib Alpha158 / Alpha360 feature sets (as inspiration for the alpha-factor leg).
