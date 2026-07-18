import yfinance as yf
import pandas as pd
import os

# Stocks grouped by sector
STOCKS = {
    "Banking": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS", "AXISBANK.NS"],
    "IT": ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"],
    "Pharma": ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "AUROPHARMA.NS"],
    "Auto": ["MARUTI.NS", "HEROMOTOCO.NS", "M&M.NS", "BAJAJ-AUTO.NS", "EICHERMOT.NS"],
    "FMCG": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "DABUR.NS"],
}

RAW_DATA_DIR = "data/raw"

def fetch_stock_data(ticker, period="5y"):
    """Fetch historical data for a single stock ticker."""
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if df.empty:
            print(f"Warning: No data returned for {ticker}")
            return None
        return df
    except Exception as e:
        print(f"Error fetching {ticker}: {e}")
        return None

def save_stock_data(ticker, sector, df):
    """Save a stock's data to CSV, tagged with its sector."""
    df = df.copy()
    df["Symbol"] = ticker
    df["Sector"] = sector
    filename = os.path.join(RAW_DATA_DIR, f"{ticker.replace('.', '_')}.csv")
    df.to_csv(filename)
    print(f"Saved {ticker} -> {filename}")

def main():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    for sector, tickers in STOCKS.items():
        for ticker in tickers:
            print(f"Fetching {ticker} ({sector})...")
            df = fetch_stock_data(ticker)
            if df is not None:
                save_stock_data(ticker, sector, df)

if __name__ == "__main__":
    main()