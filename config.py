import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base Directory of the project
BASE_DIR = Path(__file__).resolve().parent

import urllib.parse
# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "retail_sales_etl")

# SQLAlchemy Connection URL
# Using mysql-connector-python as the driver
DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{urllib.parse.quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Data Directories and CSV paths
DATA_DIR = BASE_DIR / "data"
CUSTOMERS_CSV = DATA_DIR / "customers.csv"
PRODUCTS_CSV = DATA_DIR / "products.csv"
ORDERS_CSV = DATA_DIR / "orders.csv"
ORDER_ITEMS_CSV = DATA_DIR / "order_items.csv"

# Ensure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)
