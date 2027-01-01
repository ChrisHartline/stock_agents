"""Pydantic schema for the Fundamental Analysis Agent output.

Matches the field definitions in DESIGN.md (v0.2).
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class FieldValue(BaseModel):
    value: float | int | str
    horizon: Literal["quarterly", "ttm", "annual", "daily"]
    freshness: datetime
    source: str
    justification: Optional[str] = None


class FundamentalAnalysis(BaseModel):
    ticker: str
    agent: Literal["fundamental"] = "fundamental"
    as_of: datetime

    roe: FieldValue = Field(..., description="Return on equity, TTM %")
    fcf_yield: FieldValue = Field(..., description="Free cash flow yield %")
    debt_to_equity: FieldValue = Field(..., description="Debt-to-equity ratio")
    revenue_growth: FieldValue = Field(..., description="YoY revenue growth %")
    operating_margin_trend: FieldValue = Field(
        ..., description="-1 compressing / 0 stable / +1 expanding"
    )
    ceo_tenure: FieldValue = Field(..., description="Years in role (may be missing)")
    competitive_moat: FieldValue = Field(
        ..., description="0-5 score + required justification"
    )

    summary: str = Field(..., min_length=50, description="4-6 sentence narrative")
    data_quality: Literal["complete", "partial", "missing"] = "complete"

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "agent": "fundamental",
                "as_of": "2027-01-01T00:00:00Z",
                "roe": {
                    "value": 0.147,
                    "horizon": "ttm",
                    "freshness": "2027-01-01T00:00:00Z",
                    "source": "computed",
                },
                "summary": "Strong profitability and cash generation...",
            }
        }
