"""
IBKR Data Downloader
Downloads historical data from Interactive Brokers for stocks and ETFs
"""

from ib_insync import IB, Stock, util
from datetime import datetime, timedelta
import pandas as pd
import time
import sys
from typing import List, Optional

# ============================================================================
# CONFIGURATION SECTION - EDIT THESE PARAMETERS
# ============================================================================

# Date range for data download
START_DATE = "20240101"  # Format: YYYYMMDD
END_DATE = "20241231"    # Format: YYYYMMDD

# List of tickers to download (stocks and ETFs)
TICKERS = [
    "AAPL",   # Apple stock
    "MSFT",   # Microsoft stock
    "GOOGL",  # Google stock
    "SPY",    # S&P 500 ETF
    "QQQ",    # Nasdaq 100 ETF
    "IWM",    # Russell 2000 ETF
]

# Bar size options: '1 min', '5 mins', '15 mins', '30 mins', '1 hour', '1 day', '1 week', '1 month'
BAR_SIZE = "1 day"

# What to show: 'TRADES', 'MIDPOINT', 'BID', 'ASK', 'BID_ASK', 'ADJUSTED_LAST', 'HISTORICAL_VOLATILITY'
WHAT_TO_SHOW = "TRADES"

# Exchange (use 'SMART' for automatic routing)
EXCHANGE = "SMART"

# Currency
CURRENCY = "USD"

# Output directory for CSV files
OUTPUT_DIR = "./ibkr_data"

# ============================================================================
# RATE LIMITING CONFIGURATION
# ============================================================================

# IBKR allows approximately 60 historical data requests per 10 minutes
# We'll use conservative limits to avoid pacing violations
REQUESTS_PER_BATCH = 50  # Number of requests before taking a long break
DELAY_BETWEEN_REQUESTS = 11  # Seconds between individual requests
LONG_BREAK_DURATION = 600  # Seconds (10 minutes) break after batch

# ============================================================================
# CONNECTION CONFIGURATION
# ============================================================================

# Ports to try (in order)
# TWS typically uses 7496 (live) or 7497 (paper)
# IB Gateway typically uses 4001 (live) or 4002 (paper)
PORTS_TO_TRY = [7497, 7496, 4002, 4001]

# Host (usually localhost)
HOST = "127.0.0.1"

# Client ID (can be any number, but must be unique per connection)
CLIENT_ID = 1

# ============================================================================
# MAIN CODE
# ============================================================================

class IBKRDataDownloader:
    def __init__(self):
        self.ib = IB()
        self.connected = False
        self.request_count = 0

    def connect(self) -> bool:
        """
        Try to connect to IBKR using different ports
        Returns True if connection successful, False otherwise
        """
        for port in PORTS_TO_TRY:
            try:
                print(f"Attempting to connect to {HOST}:{port}...")
                self.ib.connect(HOST, port, clientId=CLIENT_ID, timeout=10)
                self.connected = True
                print(f"✓ Successfully connected to IBKR on port {port}")
                print(f"  Connection status: {self.ib.isConnected()}")
                print(f"  Account: {self.ib.managedAccounts()}")
                return True
            except Exception as e:
                print(f"✗ Failed to connect on port {port}: {str(e)}")
                continue

        print("\n❌ Could not connect to IBKR on any port.")
        print("Please ensure TWS or IB Gateway is running and API connections are enabled.")
        print("\nTo enable API connections:")
        print("1. Open TWS or IB Gateway")
        print("2. Go to File -> Global Configuration -> API -> Settings")
        print("3. Check 'Enable ActiveX and Socket Clients'")
        print("4. Add 127.0.0.1 to 'Trusted IP Addresses' if needed")
        return False

    def disconnect(self):
        """Disconnect from IBKR"""
        if self.connected:
            self.ib.disconnect()
            self.connected = False
            print("Disconnected from IBKR")

    def respect_rate_limit(self):
        """
        Implement rate limiting to respect IBKR's pacing rules
        """
        self.request_count += 1

        if self.request_count % REQUESTS_PER_BATCH == 0:
            print(f"\n⏸️  Reached {REQUESTS_PER_BATCH} requests. Taking a {LONG_BREAK_DURATION}s break...")
            print(f"   This is to respect IBKR's rate limits (60 requests per 10 minutes)")
            time.sleep(LONG_BREAK_DURATION)
            print("▶️  Resuming downloads...")
        else:
            time.sleep(DELAY_BETWEEN_REQUESTS)

    def download_data(self, ticker: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """
        Download historical data for a single ticker

        Args:
            ticker: Stock or ETF symbol
            start_date: Start date in YYYYMMDD format
            end_date: End date in YYYYMMDD format

        Returns:
            DataFrame with historical data or None if failed
        """
        try:
            # Create contract
            contract = Stock(ticker, EXCHANGE, CURRENCY)

            # Qualify the contract to ensure it's valid
            self.ib.qualifyContracts(contract)

            # Calculate duration string
            start_dt = datetime.strptime(start_date, "%Y%m%d")
            end_dt = datetime.strptime(end_date, "%Y%m%d")
            duration_days = (end_dt - start_dt).days

            # Format duration for IBKR API
            if duration_days <= 365:
                duration_str = f"{duration_days} D"
            else:
                duration_str = f"{duration_days // 365} Y"

            print(f"\n📊 Downloading {ticker}...")
            print(f"   Period: {start_date} to {end_date} ({duration_days} days)")
            print(f"   Bar size: {BAR_SIZE}")

            # Request historical data
            bars = self.ib.reqHistoricalData(
                contract,
                endDateTime=end_date,
                durationStr=duration_str,
                barSizeSetting=BAR_SIZE,
                whatToShow=WHAT_TO_SHOW,
                useRTH=True,  # Use regular trading hours only
                formatDate=1   # Format as string
            )

            if not bars:
                print(f"   ⚠️  No data returned for {ticker}")
                return None

            # Convert to DataFrame
            df = util.df(bars)

            # Add ticker column
            df.insert(0, 'ticker', ticker)

            print(f"   ✓ Downloaded {len(df)} bars for {ticker}")

            # Respect rate limits
            self.respect_rate_limit()

            return df

        except Exception as e:
            print(f"   ❌ Error downloading {ticker}: {str(e)}")

            # Check if it's a pacing violation
            if "pacing" in str(e).lower():
                print(f"   ⏸️  Pacing violation detected. Waiting {LONG_BREAK_DURATION}s...")
                time.sleep(LONG_BREAK_DURATION)

            return None

    def save_to_csv(self, df: pd.DataFrame, ticker: str):
        """Save DataFrame to CSV file"""
        import os

        # Create output directory if it doesn't exist
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        # Generate filename with date range
        filename = f"{ticker}_{START_DATE}_to_{END_DATE}.csv"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # Save to CSV
        df.to_csv(filepath, index=False)
        print(f"   💾 Saved to {filepath}")

    def download_all_tickers(self, tickers: List[str], start_date: str, end_date: str):
        """
        Download historical data for all tickers

        Args:
            tickers: List of stock/ETF symbols
            start_date: Start date in YYYYMMDD format
            end_date: End date in YYYYMMDD format
        """
        print("\n" + "="*70)
        print("IBKR DATA DOWNLOADER")
        print("="*70)
        print(f"Tickers: {', '.join(tickers)}")
        print(f"Date range: {start_date} to {end_date}")
        print(f"Bar size: {BAR_SIZE}")
        print(f"Rate limiting: {DELAY_BETWEEN_REQUESTS}s between requests")
        print("="*70)

        all_data = []
        successful = 0
        failed = 0

        for i, ticker in enumerate(tickers, 1):
            print(f"\n[{i}/{len(tickers)}] Processing {ticker}...")

            df = self.download_data(ticker, start_date, end_date)

            if df is not None and not df.empty:
                all_data.append(df)
                self.save_to_csv(df, ticker)
                successful += 1
            else:
                failed += 1

        # Save combined data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_filename = f"combined_{START_DATE}_to_{END_DATE}.csv"
            combined_filepath = f"{OUTPUT_DIR}/{combined_filename}"
            combined_df.to_csv(combined_filepath, index=False)
            print(f"\n💾 Saved combined data to {combined_filepath}")

        # Summary
        print("\n" + "="*70)
        print("DOWNLOAD SUMMARY")
        print("="*70)
        print(f"✓ Successful: {successful}")
        print(f"✗ Failed: {failed}")
        print(f"Total requests made: {self.request_count}")
        print("="*70)


def main():
    """Main function"""
    downloader = IBKRDataDownloader()

    try:
        # Connect to IBKR
        if not downloader.connect():
            sys.exit(1)

        # Download data for all tickers
        downloader.download_all_tickers(TICKERS, START_DATE, END_DATE)

    except KeyboardInterrupt:
        print("\n\n⚠️  Download interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Always disconnect
        downloader.disconnect()


if __name__ == "__main__":
    main()
