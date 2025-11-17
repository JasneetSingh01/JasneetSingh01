# IBKR Data Downloader - Setup and Usage Guide

## Overview
This script downloads historical market data from Interactive Brokers (IBKR) for stocks and ETFs with built-in rate limiting and automatic port detection.

## Features
- ✅ Configure date ranges and tickers at the top of the script
- ✅ Automatic port detection (tries TWS and IB Gateway ports)
- ✅ Built-in rate limiting to respect IBKR's 60 requests per 10 minutes limit
- ✅ Support for stocks and ETFs
- ✅ Exports data to CSV files (individual and combined)
- ✅ Error handling and retry logic
- ✅ Progress tracking and detailed logging

## Prerequisites

### 1. Interactive Brokers Account
You need an active IBKR account (live or paper trading).

### 2. Install TWS or IB Gateway
Download and install one of these:
- **Trader Workstation (TWS)**: Full trading platform
- **IB Gateway**: Lightweight API access (recommended for data downloads)

Download from: https://www.interactivebrokers.com/en/trading/tws.php

### 3. Python Environment
- Python 3.8 or higher
- pip package manager

## Installation

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install ib_insync pandas numpy
```

### Step 2: Configure TWS/IB Gateway

#### Enable API Access:
1. Open TWS or IB Gateway
2. Navigate to:
   - **TWS**: File → Global Configuration → API → Settings
   - **IB Gateway**: Configure → Settings → API → Settings
3. Enable these options:
   - ✅ Enable ActiveX and Socket Clients
   - ✅ Allow connections from localhost
   - ✅ Read-Only API (recommended for data downloads)
4. Note the Socket Port:
   - TWS Live: 7496
   - TWS Paper: 7497
   - IB Gateway Live: 4001
   - IB Gateway Paper: 4002
5. Add `127.0.0.1` to Trusted IP Addresses
6. Click OK and restart TWS/IB Gateway

#### Important Settings:
- **Auto-Logoff Time**: Set to a high value or disable (Edit → Global Configuration → Lock and Exit)
- **Market Data Subscriptions**: Ensure you have subscriptions for the data you want to download

## Configuration

Edit the configuration section at the top of `ibkr_data_downloader.py`:

```python
# Date range for data download
START_DATE = "20240101"  # Format: YYYYMMDD
END_DATE = "20241231"    # Format: YYYYMMDD

# List of tickers to download (stocks and ETFs)
TICKERS = [
    "AAPL",   # Apple stock
    "MSFT",   # Microsoft stock
    "SPY",    # S&P 500 ETF
    "QQQ",    # Nasdaq 100 ETF
]

# Bar size options: '1 min', '5 mins', '15 mins', '30 mins', '1 hour', '1 day', '1 week', '1 month'
BAR_SIZE = "1 day"

# What to show: 'TRADES', 'MIDPOINT', 'BID', 'ASK', 'BID_ASK', 'ADJUSTED_LAST', 'HISTORICAL_VOLATILITY'
WHAT_TO_SHOW = "TRADES"
```

### Configuration Options:

#### Date Range
- **START_DATE**: Beginning of data period (YYYYMMDD format)
- **END_DATE**: End of data period (YYYYMMDD format)

#### Tickers
Add any US stocks or ETFs:
```python
TICKERS = [
    "AAPL", "MSFT", "GOOGL",  # Tech stocks
    "SPY", "QQQ", "IWM",      # ETFs
    "BRK.B", "JPM", "V",      # Financial stocks
]
```

#### Bar Size
Choose your time granularity:
- `'1 min'` - 1-minute bars (limited history)
- `'5 mins'` - 5-minute bars
- `'15 mins'` - 15-minute bars
- `'30 mins'` - 30-minute bars
- `'1 hour'` - Hourly bars
- `'1 day'` - Daily bars (recommended for long periods)
- `'1 week'` - Weekly bars
- `'1 month'` - Monthly bars

#### Data Type (WHAT_TO_SHOW)
- `'TRADES'` - Actual trades (most common)
- `'MIDPOINT'` - Midpoint between bid/ask
- `'BID'` - Bid prices
- `'ASK'` - Ask prices
- `'BID_ASK'` - Both bid and ask
- `'ADJUSTED_LAST'` - Adjusted for splits/dividends

## Usage

### Step 1: Start TWS or IB Gateway
1. Launch TWS or IB Gateway
2. Log in with your credentials
3. Ensure API is enabled (see Configuration section)

### Step 2: Run the Script

```bash
python ibkr_data_downloader.py
```

### What Happens:
1. Script tries to connect to IBKR on different ports automatically
2. Downloads data for each ticker sequentially
3. Implements delays between requests (11 seconds default)
4. Takes 10-minute breaks after every 50 requests
5. Saves individual CSV files per ticker
6. Creates a combined CSV file with all data

### Output:
Data is saved to `./ibkr_data/` directory:
- `AAPL_20240101_to_20241231.csv` - Individual ticker files
- `MSFT_20240101_to_20241231.csv`
- `combined_20240101_to_20241231.csv` - All data combined

## Rate Limiting

IBKR enforces strict rate limits to prevent API abuse:

### Limits:
- **Historical Data**: ~60 requests per 10 minutes
- **Pacing Violations**: Result in temporary bans

### Built-in Protection:
```python
REQUESTS_PER_BATCH = 50       # Requests before long break
DELAY_BETWEEN_REQUESTS = 11   # Seconds between requests
LONG_BREAK_DURATION = 600     # 10-minute break after batch
```

### Customization:
You can adjust these values, but be conservative:
- **Decrease delays** = Risk pacing violations
- **Increase delays** = Slower but safer

## Port Selection

The script automatically tries these ports in order:
1. **7497** - TWS Paper Trading
2. **7496** - TWS Live Trading
3. **4002** - IB Gateway Paper Trading
4. **4001** - IB Gateway Live Trading

You can customize the port order:
```python
PORTS_TO_TRY = [7497, 7496, 4002, 4001]
```

## Troubleshooting

### Connection Failed
**Problem**: Cannot connect to IBKR on any port

**Solutions**:
1. Verify TWS/IB Gateway is running
2. Check API is enabled in settings
3. Ensure correct port is configured
4. Add `127.0.0.1` to Trusted IPs
5. Disable firewall temporarily to test
6. Check client ID is not already in use

### No Data Returned
**Problem**: Connection successful but no data downloaded

**Solutions**:
1. **Market Data Subscription**: Ensure you have appropriate subscriptions
   - TWS: Account → Market Data Subscriptions
2. **Invalid Ticker**: Verify ticker symbol is correct
3. **Date Range**: Check date range is valid (not in future, not too old)
4. **Market Hours**: Try `useRTH=False` for extended hours

### Pacing Violations
**Problem**: "Pacing violation" error messages

**Solutions**:
1. Increase `DELAY_BETWEEN_REQUESTS` to 15-20 seconds
2. Decrease `REQUESTS_PER_BATCH` to 40-45
3. Wait 10 minutes before retrying
4. Download data in smaller batches

### Permission Errors
**Problem**: "No market data permissions" error

**Solutions**:
1. Verify you have market data subscriptions for the exchanges
2. For paper trading, ensure paper account has demo data enabled
3. Check account permissions in TWS

## Data Format

### Output CSV Columns:
- `ticker` - Stock/ETF symbol
- `date` - Trading date/time
- `open` - Opening price
- `high` - High price
- `low` - Low price
- `close` - Closing price
- `volume` - Trading volume
- `average` - Average price (TWA)
- `barCount` - Number of trades

### Example:
```csv
ticker,date,open,high,low,close,volume,average,barCount
AAPL,2024-01-02,184.22,186.15,183.89,185.64,50389300,185.23,325789
AAPL,2024-01-03,185.89,187.23,185.12,186.99,48229100,186.45,312456
```

## Advanced Usage

### Download Multiple Years
```python
START_DATE = "20200101"
END_DATE = "20241231"
```
**Note**: For periods >1 year with small bar sizes, you may hit data limits.

### Intraday Data
For high-frequency data, use smaller bar sizes:
```python
BAR_SIZE = "1 min"
START_DATE = "20241201"  # Last 30 days only
END_DATE = "20241231"
```

### International Stocks
For non-US stocks, specify the exchange:
```python
EXCHANGE = "LSE"  # London Stock Exchange
CURRENCY = "GBP"
```

## Best Practices

1. **Start Small**: Test with 2-3 tickers first
2. **Paper Trading**: Use paper trading account for testing
3. **Market Data**: Ensure you have required subscriptions
4. **Be Patient**: Respect rate limits, don't rush
5. **Monitor Logs**: Watch for errors and warnings
6. **Backup Data**: Save downloaded data to multiple locations
7. **Regular Downloads**: Download data daily to avoid large batches

## Support

### IBKR API Documentation
- API Reference: https://interactivebrokers.github.io/tws-api/
- ib_insync Docs: https://ib-insync.readthedocs.io/

### Common Resources
- IBKR Client Portal: https://www.interactivebrokers.com
- API Forum: https://groups.io/g/insync

## License
This script is provided as-is for educational purposes.
