# Stock Agents — Design Specification

**Version:** 0.2  
**Date:** 2027-01-01  
**Repo:** https://github.com/ChrisHartline/stock_agents

## User Story

As a user (or Grok Bot), I provide one or more stock tickers (single or batch of ~24). The system runs parallel analysis agents (fundamental, technical, and optionally alpha-factor), then an evaluator synthesizes the results into a structured report that highlights convergence, divergence, data quality, and horizon mismatches. The human makes the final decision; the system does not issue buy/sell/hold recommendations.

This pattern is a reusable enterprise agentic workflow template and a companion to other Abby tools.

## High-Level Architecture

```
User / Grok Bot
       ↓
  Dispatcher (code)
       ↓
  ┌───────────────────────────┐
  │ Parallel Agents          │
  │ • Fundamental          │
  │ • Technical            │
  │ • Alpha Factor (opt.)  │
  └───────────────────────────┘
       ↓
  Evaluator (reporter / synthesis)
       ↓
  Structured JSON + short narrative
       ↓
  Human / Downstream
```

### Code vs Knowledge Base

- **Code:** Deterministic skeleton — shared JSON schemas, parallel dispatch, Alpha Vantage clients, freshness checks, field validation, rate-limit handling, structured output emission. Testable and version-controlled.
- **Knowledge base:** Interpretive content — research papers (Avramov et al. on fundamental/technical divergence, AQR style integration, etc.), reconciliation heuristics (fundamentals tell you what, technicals tell you when), moat scoring rubrics, factor decay rules. Agents retrieve rather than hard-code these. Grok Bots can maintain and update the corpus.

## Data Source

Primary: **Alpha Vantage** (premium key available).
- Fundamentals: `OVERVIEW`, `INCOME_STATEMENT`, `BALANCE_SHEET`, `CASH_FLOW`, `EARNINGS`.
- Technicals: `TIME_SERIES_DAILY_ADJUSTED` + indicator endpoints (`RSI`, `SMA`, `MACD`, `ATR`, etc.).
- No SEC filing scrapers required for the core fields.

Environment variable for the API key. Design for caching and batch-friendly calls. Grok Bots own scheduled refresh and decay monitoring.

## Shared Principles

- Semi-quantitative: every qualitative judgment becomes a bounded numeric scale (0–5 or -1 to +1) plus a short required justification string so the evaluator can compute with it.
- Horizon tagging: every field carries `horizon` (`quarterly` / `ttm` / `annual` / `daily`) and a `freshness` timestamp.
- Structured JSON output from every agent, validated against a shared schema.
- Evaluator is a reporter/synthesizer, not a decision engine. It flags convergence and divergence; the human decides.
- Support single ticker or batch. Parallel execution where possible.

## Agent Schemas

### Fundamental Analysis Agent (7 fields)

| Field | Type | Scale / Notes | Source | Cadence |
|-------|------|---------------|--------|---------|
| roe | float | % (TTM) | computed from INCOME_STATEMENT + BALANCE_SHEET | quarterly |
| fcf_yield | float | % | CASH_FLOW free cash flow / market cap from OVERVIEW | quarterly |
| debt_to_equity | float | ratio | BALANCE_SHEET | quarterly |
| revenue_growth | float | YoY % | INCOME_STATEMENT | quarterly |
| operating_margin_trend | int | -1 (compressing) / 0 (stable) / +1 (expanding) | 3-quarter slope of operating margin | quarterly |
| ceo_tenure | int | years in role (flag if missing) | external / pinned profile (not in Alpha Vantage) | annual |
| competitive_moat | int + text | 0–5 + required 1-sentence justification. Rubric: pricing power, switching costs, network effects, cost advantage (up to 1 pt each) | agent inference + knowledge base | per run |

Plus required `summary` field: 4–6 sentences covering what the numbers do not say.

Every field: `value`/`score`, `horizon`, `freshness`, `source`.

### Technical Analysis Agent (7 fields)

| Field | Type | Scale / Notes | Source | Cadence |
|-------|------|---------------|--------|---------|
| trend_direction | int | -1 down / 0 sideways / +1 up | price vs SMA20 & SMA50 | daily |
| momentum | int | -2 to +2 (MACD histogram bucketed) | MACD | daily |
| rsi | float | 0–100 | RSI(14) | daily |
| volatility_regime | int | 0 compressed / 1 normal / 2 expanded | Bollinger width or ATR vs own average | daily |
| volume_confirmation | int | -1 / 0 / +1 | OBV or volume slope vs price slope | daily |
| key_level_proximity | float | 0 (far) to 1 (sitting on support/resistance) | recent swing highs/lows | daily |
| signal_horizon_days | int | consecutive days the trend has held | computed | daily |

Plus required `summary` field: 4–6 sentences. All fields carry daily `horizon` and `freshness`.

### Alpha Factor Agent (optional third leg)

Numerical alpha factors (Qlib Alpha158/360 style or custom formulaic). Output is a vector of factor values, optional cross-sectional ranks, and a decay note. Grok Bot monitors historical IC and flags staleness. Treated as an additional orthogonal signal, not a recommendation.

## Evaluator Contract

Receives the JSON objects from active agents and produces:

1. Per-ticker structured object with each agent’s fields, a `divergence_flag` (true when fundamental and technical directionally oppose), a `convergence_score` (0–1), and data-quality notes.
2. One-line plain-English summary per ticker highlighting the most important agreement or conflict and any horizon mismatch (e.g., strong daily technical on stale quarterly fundamentals).
3. Batch-level dashboard of divergence flags so attention focuses on disagreements or full convergence.
4. Explicit note: “Human decision required.”

Research grounding: fundamental and technical recommendations diverge ~1/3 of the time (Avramov et al.); professionals weight fundamentals more heavily and treat technicals as timing. Combined scoring often outperforms separate style portfolios.

## Grok Bot Integration

- Scheduled data collection and refresh.
- Factor decay monitoring and IC tracking.
- Optional nightly or on-demand batch runs for a watchlist.
- Memory of prior evaluations.

## Open Items / Next Steps

- [x] Design document refined and on main.
- [ ] Implement fundamental agent on `fundamental-analysis-agent` branch (Alpha Vantage client, Pydantic/JSON schema, structured output).
- [ ] Shared schema package.
- [ ] Technical agent.
- [ ] Evaluator.
- [ ] Alpha-factor leg.
- [ ] Caching and rate-limit strategy.
- [ ] Example runs and fixtures.

## References

- Alpha Vantage docs: https://www.alphavantage.co/documentation/
- Avramov et al. on fundamental vs technical signal divergence.
- AQR style-integration work.
- Qlib Alpha158 / Alpha360 feature sets.
