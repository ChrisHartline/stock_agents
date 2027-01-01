"""Fundamental Analysis Agent.

Computes the 7 fields defined in DESIGN.md from Alpha Vantage data
and returns a validated FundamentalAnalysis object.
"""

from datetime import datetime, timezone
from typing import Optional

from .client import AlphaVantageClient
from .schema import FieldValue, FundamentalAnalysis


class FundamentalAgent:
    def __init__(self, client: Optional[AlphaVantageClient] = None):
        self.client = client or AlphaVantageClient()

    def analyze(self, ticker: str) -> FundamentalAnalysis:
        # TODO: implement field calculations from Alpha Vantage endpoints
        # For now return a skeleton that satisfies the schema so the
        # evaluator contract can be developed in parallel.
        now = datetime.now(timezone.utc)

        def fv(value, horizon, source, justification=None):
            return FieldValue(
                value=value,
                horizon=horizon,
                freshness=now,
                source=source,
                justification=justification,
            )

        return FundamentalAnalysis(
            ticker=ticker.upper(),
            as_of=now,
            roe=fv(0.0, "ttm", "placeholder"),
            fcf_yield=fv(0.0, "quarterly", "placeholder"),
            debt_to_equity=fv(0.0, "quarterly", "placeholder"),
            revenue_growth=fv(0.0, "quarterly", "placeholder"),
            operating_margin_trend=fv(0, "quarterly", "placeholder"),
            ceo_tenure=fv(0, "annual", "missing"),
            competitive_moat=fv(
                0,
                "annual",
                "agent",
                justification="Placeholder — rubric not yet applied",
            ),
            summary=(
                "Placeholder summary. Implement calculation of the seven fields "
                "from Alpha Vantage OVERVIEW, INCOME_STATEMENT, BALANCE_SHEET, "
                "and CASH_FLOW endpoints, then replace this text with a 4–6 "
                "sentence narrative that captures what the numbers do not say."
            ),
            data_quality="partial",
        )
