# IBKR Data Downloader - Example Configurations

## Example 1: Download Daily Data for Tech Stocks (1 Year)

```python
# Date range for data download
START_DATE = "20230101"
END_DATE = "20231231"

# List of tickers
TICKERS = [
    "AAPL",   # Apple
    "MSFT",   # Microsoft
    "GOOGL",  # Google
    "AMZN",   # Amazon
    "META",   # Meta
    "NVDA",   # Nvidia
    "TSLA",   # Tesla
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

**Expected Runtime**: ~2 minutes (7 tickers × 11 sec delay)

---

## Example 2: Download ETF Data (YTD)

```python
# Date range - Year to Date
START_DATE = "20240101"
END_DATE = "20241231"

# Popular ETFs
TICKERS = [
    "SPY",    # S&P 500
    "QQQ",    # Nasdaq 100
    "IWM",    # Russell 2000
    "DIA",    # Dow Jones
    "VTI",    # Total Market
    "EEM",    # Emerging Markets
    "GLD",    # Gold
    "TLT",    # 20+ Year Treasury
    "HYG",    # High Yield Corporate
    "LQD",    # Investment Grade Corporate
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

**Expected Runtime**: ~2 minutes (10 tickers × 11 sec delay)

---

## Example 3: Intraday Data (Last Week, 5-min bars)

```python
# Recent data only (last 7 days)
START_DATE = "20241210"  # Adjust to recent date
END_DATE = "20241217"

# Focus on high-volume stocks
TICKERS = [
    "SPY",
    "AAPL",
    "TSLA",
]

BAR_SIZE = "5 mins"
WHAT_TO_SHOW = "TRADES"
```

**Note**: Intraday data has limited history (typically 30-60 days)

---

## Example 4: Long-Term Historical Data (5 Years, Weekly)

```python
# 5-year period
START_DATE = "20190101"
END_DATE = "20241231"

# Diversified portfolio
TICKERS = [
    # Large Cap
    "AAPL", "MSFT", "GOOGL",
    # ETFs
    "SPY", "QQQ", "IWM",
    # Sectors
    "XLF",  # Financial
    "XLE",  # Energy
    "XLK",  # Technology
    "XLV",  # Healthcare
]

BAR_SIZE = "1 week"  # Weekly data for long periods
WHAT_TO_SHOW = "ADJUSTED_LAST"  # Adjusted for splits/dividends
```

---

## Example 5: Sector Rotation Analysis

```python
START_DATE = "20230101"
END_DATE = "20241231"

# All 11 SPDR Sector ETFs
TICKERS = [
    "XLC",  # Communication Services
    "XLY",  # Consumer Discretionary
    "XLP",  # Consumer Staples
    "XLE",  # Energy
    "XLF",  # Financials
    "XLV",  # Health Care
    "XLI",  # Industrials
    "XLB",  # Materials
    "XLRE", # Real Estate
    "XLK",  # Technology
    "XLU",  # Utilities
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

---

## Example 6: Dividend Aristocrats

```python
START_DATE = "20220101"
END_DATE = "20241231"

# Select dividend aristocrats
TICKERS = [
    "JNJ",   # Johnson & Johnson
    "PG",    # Procter & Gamble
    "KO",    # Coca-Cola
    "PEP",   # PepsiCo
    "WMT",   # Walmart
    "MCD",   # McDonald's
    "TGT",   # Target
    "LOW",   # Lowe's
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "ADJUSTED_LAST"  # Include dividend adjustments
```

---

## Example 7: Cryptocurrency ETFs

```python
START_DATE = "20230101"
END_DATE = "20241231"

# Crypto-related ETFs
TICKERS = [
    "BITO",  # Bitcoin Strategy ETF
    "BITI",  # Bitcoin Inverse ETF
    "GBTC",  # Grayscale Bitcoin Trust
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

---

## Example 8: International Markets

```python
START_DATE = "20230101"
END_DATE = "20241231"

# International ETFs
TICKERS = [
    "EFA",   # MSCI EAFE (Developed Markets ex-US)
    "EEM",   # MSCI Emerging Markets
    "FXI",   # China Large Cap
    "EWJ",   # Japan
    "EWG",   # Germany
    "EWU",   # United Kingdom
    "EWC",   # Canada
    "INDA",  # India
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

---

## Example 9: High-Frequency Trading Data (Single Stock)

```python
# Very recent data only
START_DATE = "20241216"
END_DATE = "20241217"

# Single highly liquid stock
TICKERS = [
    "SPY",
]

BAR_SIZE = "1 min"
WHAT_TO_SHOW = "TRADES"

# For HFT, you might want faster processing:
DELAY_BETWEEN_REQUESTS = 5  # Minimum recommended
```

**Warning**: 1-minute data generates many bars and uses more API requests

---

## Example 10: Volatility Products

```python
START_DATE = "20230101"
END_DATE = "20241231"

# Volatility ETFs/ETNs
TICKERS = [
    "VXX",   # Short-term VIX futures
    "UVXY",  # 2x VIX Short-Term
    "SVXY",  # Inverse VIX Short-Term
]

BAR_SIZE = "1 day"
WHAT_TO_SHOW = "TRADES"
```

---

## Bulk Download Strategy

For downloading 50+ tickers, split into batches to avoid long waits:

### Batch 1: Large Cap Stocks (25 tickers)
```python
TICKERS = ["AAPL", "MSFT", "GOOGL", ...]  # First 25
```

### Batch 2: Mid Cap Stocks (25 tickers)
```python
TICKERS = ["ROKU", "SNAP", "PINS", ...]  # Next 25
```

### Batch 3: ETFs (25 tickers)
```python
TICKERS = ["SPY", "QQQ", "IWM", ...]  # Last 25
```

Run script three times, changing `TICKERS` each time.

---

## Tips for Large Downloads

### Maximize Efficiency:
```python
# Daily data - no problem with long periods
BAR_SIZE = "1 day"
START_DATE = "20200101"
END_DATE = "20241231"
TICKERS = ["AAPL", "MSFT", ...]  # 20-30 tickers per run
```

### Intraday Data - Use Recent Dates:
```python
# 1-minute bars - only recent data
BAR_SIZE = "1 min"
START_DATE = "20241201"  # Last 30 days max
END_DATE = "20241231"
TICKERS = ["SPY", "AAPL"]  # 1-2 tickers per run
```

### Reduce Rate Limit Issues:
```python
# Conservative settings
REQUESTS_PER_BATCH = 40
DELAY_BETWEEN_REQUESTS = 15
LONG_BREAK_DURATION = 660  # 11 minutes
```

---

## Data Analysis After Download

Once you have the CSV files, you can analyze them with pandas:

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv('ibkr_data/AAPL_20230101_to_20231231.csv')

# Convert date to datetime
df['date'] = pd.to_datetime(df['date'])
df.set_index('date', inplace=True)

# Calculate returns
df['returns'] = df['close'].pct_change()

# Plot
df['close'].plot(figsize=(12,6), title='AAPL Price')
plt.show()

# Calculate statistics
print(f"Average Daily Return: {df['returns'].mean():.4f}")
print(f"Volatility: {df['returns'].std():.4f}")
print(f"Max Drawdown: {(df['close'] / df['close'].cummax() - 1).min():.4f}")
```

---

## Troubleshooting Examples

### If Download is Too Slow:
```python
# Reduce delay (risky - may hit pacing violations)
DELAY_BETWEEN_REQUESTS = 8

# Or download fewer tickers
TICKERS = ["SPY", "QQQ", "IWM"]  # Only 3 tickers
```

### If Getting Pacing Violations:
```python
# Increase delays
DELAY_BETWEEN_REQUESTS = 20
REQUESTS_PER_BATCH = 30
LONG_BREAK_DURATION = 720  # 12 minutes
```

### If Connection Fails:
```python
# Try specific port
PORTS_TO_TRY = [7497]  # Only paper trading port

# Or change client ID if conflict
CLIENT_ID = 2
```
