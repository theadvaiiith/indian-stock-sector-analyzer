import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pandas as pd
import numpy as np
from clean_data import clean_stock_df

def make_sample_df():
    """Build a small fake dataframe that mimics raw yfinance output."""
    dates = pd.date_range("2023-01-01", periods=5, freq="D", tz="Asia/Kolkata")
    df = pd.DataFrame({
        "Date": dates,
        "Open": [100, 102, np.nan, 105, 107],
        "High": [101, 103, 104, 106, 108],
        "Low": [99, 101, 102, 104, 106],
        "Close": [100.5, 102.5, np.nan, 105.5, 107.5],
        "Volume": [1000, 1100, 1050, 1200, 1150],
        "Dividends": [0.0, 0.0, 0.0, 0.0, 0.0],
        "Stock Splits": [0.0, 0.0, 0.0, 0.0, 0.0],
        "Symbol": ["TEST.NS"] * 5,
        "Sector": ["Test"] * 5,
    })
    return df

def test_timezone_removed():
    """Cleaned dates should not carry timezone info."""
    df = make_sample_df()
    cleaned = clean_stock_df(df)
    assert cleaned["Date"].dt.tz is None

def test_missing_values_filled():
    """Missing Open/Close should be forward-filled, not left as NaN."""
    df = make_sample_df()
    cleaned = clean_stock_df(df)
    assert cleaned["Open"].isnull().sum() == 0
    assert cleaned["Close"].isnull().sum() == 0

def test_daily_return_calculated():
    """Daily_Return should exist and first row should be NaN (no prior day)."""
    df = make_sample_df()
    cleaned = clean_stock_df(df)
    assert "Daily_Return" in cleaned.columns
    assert pd.isna(cleaned["Daily_Return"].iloc[0])
    assert not pd.isna(cleaned["Daily_Return"].iloc[1])

def test_no_duplicate_dates():
    """Duplicate (Date, Symbol) rows should be removed."""
    df = make_sample_df()
    duplicated_row = df.iloc[[0]]
    df_with_dupe = pd.concat([df, duplicated_row], ignore_index=True)
    cleaned = clean_stock_df(df_with_dupe)
    assert cleaned.duplicated(subset=["Date", "Symbol"]).sum() == 0

def test_sorted_by_date():
    """Output should be sorted chronologically."""
    df = make_sample_df()
    shuffled = df.sample(frac=1).reset_index(drop=True)  # shuffle rows
    cleaned = clean_stock_df(shuffled)
    assert cleaned["Date"].is_monotonic_increasing