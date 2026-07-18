import subprocess
import sys
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

STAGES = [
    "src/fetch_data.py",
    "src/clean_data.py",
    "src/load_to_db.py",
    "src/analysis.py",
    "src/visualize.py",
    "src/export_excel.py",
]

def run_stage(script):
    logger.info(f"Running {script}...")
    result = subprocess.run([sys.executable, script], capture_output=True, text=True)
    if result.returncode != 0:
        logger.error(f"{script} failed:\n{result.stderr}")
        return False
    logger.info(f"{script} completed successfully.")
    return True

def main():
    for stage in STAGES:
        success = run_stage(stage)
        if not success:
            logger.error("Pipeline stopped due to failure.")
            return
    logger.info("Full pipeline completed successfully.")

if __name__ == "__main__":
    main()