import logging
import sys
from pathlib import Path

# Base logging directory
LOG_DIR = Path(__file__).resolve().parent
LOG_FILE = LOG_DIR / "pipeline.log"

# Define log format
LOG_FORMAT = "%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"

def setup_logger():
    """Sets up a logger that logs to both a file and standard output."""
    logger = logging.getLogger("retail_sales_pipeline")
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers if logger is already initialized
    if not logger.handlers:
        formatter = logging.Formatter(LOG_FORMAT)

        # File Handler
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.INFO)
        logger.addHandler(file_handler)

        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(logging.INFO)
        logger.addHandler(console_handler)

    return logger

# Singleton-like instance for import
logger = setup_logger()
