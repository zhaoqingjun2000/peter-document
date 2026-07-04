# peter-document

This repository includes a small stock quote command line helper. I searched GitHub for stock APIs and selected [`ranaroussi/yfinance`](https://github.com/ranaroussi/yfinance), a popular open-source Yahoo Finance API wrapper. Because package installation from GitHub/PyPI can be blocked in some environments, the included `stock_query.py` helper uses Python's standard library and Yahoo Finance's public chart endpoint directly, so you can query stocks without extra dependencies.

## Optional GitHub stock API install

When network access to GitHub or PyPI is available, install the GitHub stock API wrapper with one of these commands:

```bash
python3 -m pip install git+https://github.com/ranaroussi/yfinance.git
```

or:

```bash
python3 -m pip install -r requirements.txt
```

## Query a stock

```bash
python3 stock_query.py AAPL
```

Replace `AAPL` with any supported ticker symbol, such as `MSFT` or `TSLA`.

> Note: Yahoo Finance data is generally intended for personal, research, or educational use. Review Yahoo Finance terms before using the data commercially.
