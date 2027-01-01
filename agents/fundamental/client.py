"""Alpha Vantage client for fundamental data.

Uses the premium API key from environment variable ALPHA_VANTAGE_API_KEY.
Designed for the fields defined in DESIGN.md.
"""

import os
from typing import Any, Dict, Optional

import httpx

BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        if not self.api_key:
            raise ValueError("ALPHA_VANTAGE_API_KEY not set")
        self.client = httpx.Client(timeout=30.0)

    def _get(self, function: str, symbol: str, **params: Any) -> Dict[str, Any]:
        query = {
            "function": function,
            "symbol": symbol,
            "apikey": self.api_key,
            **params,
        }
        resp = self.client.get(BASE_URL, params=query)
        resp.raise_for_status()
        data = resp.json()
        if "Error Message" in data or "Note" in data:
            raise RuntimeError(f"Alpha Vantage error: {data}")
        return data

    def overview(self, symbol: str) -> Dict[str, Any]:
        return self._get("OVERVIEW", symbol)

    def income_statement(self, symbol: str) -> Dict[str, Any]:
        return self._get("INCOME_STATEMENT", symbol)

    def balance_sheet(self, symbol: str) -> Dict[str, Any]:
        return self._get("BALANCE_SHEET", symbol)

    def cash_flow(self, symbol: str) -> Dict[str, Any]:
        return self._get("CASH_FLOW", symbol)

    def earnings(self, symbol: str) -> Dict[str, Any]:
        return self._get("EARNINGS", symbol)
