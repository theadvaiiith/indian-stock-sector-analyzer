import pandas as pd
import numpy as np
import os
import glob
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

RAW_DATA_DIR = "data/raw"
PROCESSED_DATA_DIR = "data/processed"

def load_raw_csv(filepath):
    """Load a single raw CSV file."""
    try:
        df = pd.read_csv(filepath, parse_dates=["Date"])
        return df
    except Exception as e:
        logger.error(f"Failed to load {filepath}: {e}")
        return None

def clean_stock_df(df):
    """Clean a single stock's dataframe."""
    df = df.copy()

    # Strip timezone info so dates are comparable across files
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)

    # Sort by date, just in case
    df = df.sort_values("Date").reset_index(drop=True)

    # Drop exact duplicate rows (same date, same symbol)
    df = df.drop_duplicates(subset=["Date", "Symbol"])

    # Check for missing values in core price columns
    core_cols = ["Open", "High", "Low", "Close", "Volume"]
    missing_before = df[core_cols].isnull().sum().sum()
    if missing_before > 0:
        logger.warning(f"{df['Symbol'].iloc[0]}: {missing_before} missing values found, forward-filling")
        df[core_cols] = df[core_cols].fillna(method="ffill")

    # Drop rows where Close is still missing after ffill (can't compute returns without it)
    df = df.dropna(subset=["Close"])

    # Derived columns
    df["Daily_Return"] = df["Close"].pct_change()
    df["Rolling_30D_Avg"] = df["Close"].rolling(window=30).mean()
    df["Volatility_30D"] = df["Daily_Return"].rolling(window=30).std()

    return df

def process_all_files():
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    csv_files = glob.glob(os.path.join(RAW_DATA_DIR, "*.csv"))

    if not csv_files:
        logger.error("No raw CSV files found. Run fetch_data.py first.")
        return

    all_data = []
    for filepath in csv_files:
        filename = os.path.basename(filepath)
        logger.info(f"Processing {filename}...")
        df = load_raw_csv(filepath)
        if df is None or df.empty:
            logger.warning(f"Skipping {filename} — empty or unreadable")
            continue

        cleaned = clean_stock_df(df)
        output_path = os.path.join(PROCESSED_DATA_DIR, filename)
        cleaned.to_csv(output_path, index=False)
        logger.info(f"Saved cleaned data -> {output_path}")
        all_data.append(cleaned)

    # Also save one combined file — useful for cross-sector analysis later
    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
        combined_path = os.path.join(PROCESSED_DATA_DIR, "all_stocks_combined.csv")
        combined.to_csv(combined_path, index=False)
        logger.info(f"Saved combined dataset -> {combined_path} ({len(combined)} rows)")

if __name__ == "__main__":
    process_all_files()