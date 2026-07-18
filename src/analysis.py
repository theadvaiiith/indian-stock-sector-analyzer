import pandas as pd
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

def get_connection():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        return conn
    except Error as e:
        logger.error(f"Failed to connect to MySQL: {e}")
        return None

def run_query(conn, query):
    """Run a SQL query and return results as a pandas DataFrame."""
    return pd.read_sql(query, conn)

def sector_overall_returns(conn):
    """Total return per sector over the full period, using first vs last close per stock."""
    query = """
        SELECT symbol, sector, date, close
        FROM stock_prices
        ORDER BY symbol, date
    """
    df = run_query(conn, query)

    # For each stock: (last close - first close) / first close
    results = []
    for symbol, group in df.groupby("symbol"):
        group = group.sort_values("date")
        first_close = group["close"].iloc[0]
        last_close = group["close"].iloc[-1]
        total_return = (last_close - first_close) / first_close * 100
        sector = group["sector"].iloc[0]
        results.append({"symbol": symbol, "sector": sector, "total_return_pct": total_return})

    returns_df = pd.DataFrame(results)
    sector_avg = returns_df.groupby("sector")["total_return_pct"].mean().sort_values(ascending=False)
    return returns_df, sector_avg

def sector_volatility(conn):
    """Average 30-day volatility per sector."""
    query = """
        SELECT symbol, sector, AVG(volatility_30d) as avg_volatility
        FROM stock_prices
        WHERE volatility_30d IS NOT NULL
        GROUP BY symbol, sector
    """
    df = run_query(conn, query)
    sector_vol = df.groupby("sector")["avg_volatility"].mean().sort_values(ascending=False)
    return df, sector_vol

def sector_correlation_matrix(conn):
    """Correlation of daily returns between sectors (using sector-average daily return)."""
    query = """
        SELECT date, sector, AVG(daily_return) as avg_daily_return
        FROM stock_prices
        WHERE daily_return IS NOT NULL
        GROUP BY date, sector
    """
    df = run_query(conn, query)
    pivot = df.pivot(index="date", columns="sector", values="avg_daily_return")
    corr_matrix = pivot.corr()
    return corr_matrix

def risk_adjusted_return(returns_df, vol_df):
    """Simplified Sharpe-style ratio: return / volatility, per sector."""
    merged = returns_df.merge(vol_df, on=["symbol", "sector"])
    merged["risk_adjusted"] = merged["total_return_pct"] / (merged["avg_volatility"] * 100)
    sector_score = merged.groupby("sector")["risk_adjusted"].mean().sort_values(ascending=False)
    return sector_score

def main():
    conn = get_connection()
    if conn is None:
        logger.error("Could not connect to database.")
        return

    logger.info("Calculating sector-wise total returns...")
    returns_df, sector_avg_returns = sector_overall_returns(conn)
    print("\n=== Average Total Return by Sector (%) ===")
    print(sector_avg_returns)

    logger.info("Calculating sector-wise volatility...")
    vol_df, sector_avg_vol = sector_volatility(conn)
    print("\n=== Average 30-Day Volatility by Sector ===")
    print(sector_avg_vol)

    logger.info("Calculating sector correlation matrix...")
    corr_matrix = sector_correlation_matrix(conn)
    print("\n=== Sector Correlation Matrix (Daily Returns) ===")
    print(corr_matrix.round(3))

    logger.info("Calculating risk-adjusted returns...")
    risk_adjusted = risk_adjusted_return(returns_df, vol_df)
    print("\n=== Risk-Adjusted Return Score by Sector (higher = better) ===")
    print(risk_adjusted)

    # Save results for use in visualize.py
    returns_df.to_csv("data/processed/sector_returns_by_stock.csv", index=False)
    sector_avg_returns.to_csv("data/processed/sector_avg_returns.csv")
    vol_df.to_csv("data/processed/sector_volatility_by_stock.csv", index=False)
    corr_matrix.to_csv("data/processed/sector_correlation_matrix.csv")
    logger.info("Saved analysis outputs to data/processed/")

    conn.close()

if __name__ == "__main__":
    main()