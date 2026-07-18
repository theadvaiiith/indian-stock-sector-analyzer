import pandas as pd
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROCESSED_DIR = "data/processed"
OUTPUT_PATH = "data/processed/sector_analysis_report.xlsx"

def load_data():
    returns_by_stock = pd.read_csv(os.path.join(PROCESSED_DIR, "sector_returns_by_stock.csv"))
    sector_avg_returns = pd.read_csv(
        os.path.join(PROCESSED_DIR, "sector_avg_returns.csv"), index_col=0
    )
    vol_by_stock = pd.read_csv(os.path.join(PROCESSED_DIR, "sector_volatility_by_stock.csv"))
    corr_matrix = pd.read_csv(
        os.path.join(PROCESSED_DIR, "sector_correlation_matrix.csv"), index_col=0
    )
    return returns_by_stock, sector_avg_returns, vol_by_stock, corr_matrix

def build_pivot_table(returns_by_stock):
    """Pivot: stocks as rows, sector as a column, return as value."""
    pivot = returns_by_stock.pivot_table(
        index="symbol", columns="sector", values="total_return_pct", aggfunc="first"
    )
    return pivot

def main():
    returns_by_stock, sector_avg_returns, vol_by_stock, corr_matrix = load_data()
    pivot = build_pivot_table(returns_by_stock)

    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        returns_by_stock.to_excel(writer, sheet_name="Returns by Stock", index=False)
        sector_avg_returns.to_excel(writer, sheet_name="Sector Avg Returns")
        vol_by_stock.to_excel(writer, sheet_name="Volatility by Stock", index=False)
        corr_matrix.to_excel(writer, sheet_name="Sector Correlation")
        pivot.to_excel(writer, sheet_name="Pivot - Stock vs Sector")

    logger.info(f"Saved Excel report -> {OUTPUT_PATH}")

if __name__ == "__main__":
    main()