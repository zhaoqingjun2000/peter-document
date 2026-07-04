#!/usr/bin/env python3
"""Query stock quote information from Yahoo Finance's public chart endpoint."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def _format_number(value: Any) -> str:
    """Return a human-friendly representation for optional numeric values."""
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:,.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def _fetch_json(url: str) -> dict[str, Any]:
    request = Request(url, headers={"User-Agent": "peter-document-stock-query/1.0"})
    try:
        with urlopen(request, timeout=20) as response:  # noqa: S310 - fixed HTTPS endpoint.
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Unable to fetch quote data: {exc}") from exc


def quote(symbol: str) -> dict[str, Any]:
    """Fetch a quote snapshot for a ticker symbol."""
    normalized_symbol = symbol.upper().strip()
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{normalized_symbol}?range=5d&interval=1d"
    payload = _fetch_json(url)
    chart = payload.get("chart", {})

    if chart.get("error"):
        raise RuntimeError(chart["error"].get("description", f"No quote data for {symbol}"))

    results = chart.get("result") or []
    if not results:
        raise RuntimeError(f"No quote data returned for symbol: {symbol}")

    result = results[0]
    meta = result.get("meta", {})
    quote_rows = (result.get("indicators", {}).get("quote") or [{}])[0]
    timestamps = result.get("timestamp") or []

    closes = quote_rows.get("close") or []
    opens = quote_rows.get("open") or []
    highs = quote_rows.get("high") or []
    lows = quote_rows.get("low") or []
    volumes = quote_rows.get("volume") or []

    valid_indexes = [index for index, close in enumerate(closes) if close is not None]
    if not valid_indexes:
        raise RuntimeError(f"No close price returned for symbol: {symbol}")

    latest_index = valid_indexes[-1]
    previous_close = meta.get("previousClose")
    last_price = meta.get("regularMarketPrice") or closes[latest_index]
    change = None if previous_close is None else last_price - previous_close
    change_percent = None if previous_close in (None, 0) else change / previous_close * 100
    market_time = meta.get("regularMarketTime") or (
        timestamps[latest_index] if latest_index < len(timestamps) else None
    )

    return {
        "symbol": normalized_symbol,
        "exchange": meta.get("exchangeName"),
        "currency": meta.get("currency"),
        "last_price": last_price,
        "previous_close": previous_close,
        "change": change,
        "change_percent": change_percent,
        "open": opens[latest_index] if latest_index < len(opens) else None,
        "high": highs[latest_index] if latest_index < len(highs) else None,
        "low": lows[latest_index] if latest_index < len(lows) else None,
        "volume": volumes[latest_index] if latest_index < len(volumes) else None,
        "market_time": datetime.fromtimestamp(market_time, timezone.utc).isoformat(timespec="seconds")
        if market_time
        else "N/A",
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def print_quote(data: dict[str, Any]) -> None:
    """Print a quote snapshot in a readable table."""
    print(f"Symbol:          {data['symbol']}")
    print(f"Exchange:        {data['exchange'] or 'N/A'}")
    print(f"Currency:        {data['currency'] or 'N/A'}")
    print(f"Last price:      {_format_number(data['last_price'])}")
    print(f"Previous close:  {_format_number(data['previous_close'])}")
    print(f"Change:          {_format_number(data['change'])}")
    percent = data["change_percent"]
    print(f"Change percent:  {'N/A' if percent is None else f'{percent:,.2f}%'}")
    print(f"Open:            {_format_number(data['open'])}")
    print(f"High:            {_format_number(data['high'])}")
    print(f"Low:             {_format_number(data['low'])}")
    print(f"Volume:          {_format_number(data['volume'])}")
    print(f"Market time UTC: {data['market_time']}")
    print(f"Fetched at UTC:  {data['fetched_at']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query stock quotes from Yahoo Finance's public chart endpoint."
    )
    parser.add_argument("symbol", help="Ticker symbol, for example AAPL, MSFT, or TSLA")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        print_quote(quote(args.symbol))
    except Exception as exc:  # noqa: BLE001 - present a concise CLI error.
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
