import pandas as pd
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
import glob
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

PROCESSED_DATA_DIR = "data/processed"

def get_connection():
    """Create a MySQL connection using credentials from .env"""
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

def insert_dataframe(conn, df):
    """Insert a dataframe into stock_prices, skipping duplicates."""
    cursor = conn.cursor()
    insert_query = """
        INSERT IGNORE INTO stock_prices
        (date, open, high, low, close, volume, dividends, stock_splits,
         symbol, sector, daily_return, rolling_30d_avg, volatility_30d)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    rows_inserted = 0
    for _, row in df.iterrows():
        values = (
            row["Date"].strftime("%Y-%m-%d"),
            float(row["Open"]) if pd.notna(row["Open"]) else None,
            float(row["High"]) if pd.notna(row["High"]) else None,
            float(row["Low"]) if pd.notna(row["Low"]) else None,
            float(row["Close"]) if pd.notna(row["Close"]) else None,
            int(row["Volume"]) if pd.notna(row["Volume"]) else None,
            float(row["Dividends"]) if pd.notna(row["Dividends"]) else None,
            float(row["Stock Splits"]) if pd.notna(row["Stock Splits"]) else None,
            row["Symbol"],
            row["Sector"],
            float(row["Daily_Return"]) if pd.notna(row["Daily_Return"]) else None,
            float(row["Rolling_30D_Avg"]) if pd.notna(row["Rolling_30D_Avg"]) else None,
            float(row["Volatility_30D"]) if pd.notna(row["Volatility_30D"]) else None,
        )
        try:
            cursor.execute(insert_query, values)
            rows_inserted += cursor.rowcount
        except Error as e:
            logger.error(f"Failed to insert row for {row['Symbol']} on {row['Date']}: {e}")

    conn.commit()
    cursor.close()
    return rows_inserted

def main():
    conn = get_connection()
    if conn is None:
        logger.error("Could not connect to database. Check your .env credentials.")
        return

    combined_path = os.path.join(PROCESSED_DATA_DIR, "all_stocks_combined.csv")
    if not os.path.exists(combined_path):
        logger.error(f"{combined_path} not found. Run clean_data.py first.")
        return

    df = pd.read_csv(combined_path, parse_dates=["Date"])
    logger.info(f"Loaded {len(df)} rows from combined CSV")

    inserted = insert_dataframe(conn, df)
    logger.info(f"Inserted {inserted} new rows into stock_prices")

    conn.close()

if __name__ == "__main__":
    main()