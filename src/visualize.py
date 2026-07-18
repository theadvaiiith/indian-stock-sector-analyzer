import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROCESSED_DIR = "data/processed"
OUTPUT_DIR = "data/processed/charts"

def load_analysis_outputs():
    """Load the CSVs saved by analysis.py"""
    sector_avg_returns = pd.read_csv(
        os.path.join(PROCESSED_DIR, "sector_avg_returns.csv"), index_col=0
    ).iloc[:, 0]
    vol_df = pd.read_csv(os.path.join(PROCESSED_DIR, "sector_volatility_by_stock.csv"))
    corr_matrix = pd.read_csv(
        os.path.join(PROCESSED_DIR, "sector_correlation_matrix.csv"), index_col=0
    )
    return sector_avg_returns, vol_df, corr_matrix

def plot_sector_returns(sector_avg_returns):
    plt.figure(figsize=(8, 5))
    sector_avg_returns.sort_values(ascending=False).plot(kind="bar", color="steelblue")
    plt.title("Average Total Return by Sector (5 Years)")
    plt.ylabel("Total Return (%)")
    plt.xlabel("Sector")
    plt.xticks(rotation=0)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "sector_returns.png")
    plt.savefig(path)
    plt.close()
    logger.info(f"Saved {path}")

def plot_sector_volatility(vol_df):
    sector_vol = vol_df.groupby("sector")["avg_volatility"].mean().sort_values(ascending=False)
    plt.figure(figsize=(8, 5))
    sector_vol.plot(kind="bar", color="indianred")
    plt.title("Average 30-Day Volatility by Sector")
    plt.ylabel("Volatility")
    plt.xlabel("Sector")
    plt.xticks(rotation=0)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "sector_volatility.png")
    plt.savefig(path)
    plt.close()
    logger.info(f"Saved {path}")

def plot_correlation_heatmap(corr_matrix):
    plt.figure(figsize=(7, 6))
    sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", vmin=-1, vmax=1, fmt=".2f")
    plt.title("Sector Correlation Matrix (Daily Returns)")
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "sector_correlation_heatmap.png")
    plt.savefig(path)
    plt.close()
    logger.info(f"Saved {path}")

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    sector_avg_returns, vol_df, corr_matrix = load_analysis_outputs()

    plot_sector_returns(sector_avg_returns)
    plot_sector_volatility(vol_df)
    plot_correlation_heatmap(corr_matrix)

    logger.info("All charts generated successfully.")

if __name__ == "__main__":
    main()

