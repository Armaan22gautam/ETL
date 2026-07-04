import pandas as pd
from config import CUSTOMERS_CSV, PRODUCTS_CSV, ORDERS_CSV, ORDER_ITEMS_CSV
from logger import logger

def extract_customers() -> pd.DataFrame:
    """Extracts customer data from CSV."""
    logger.info(f"Extracting customers from {CUSTOMERS_CSV}...")
    try:
        df = pd.read_csv(CUSTOMERS_CSV)
        logger.info(f"Successfully extracted customers. Raw shape: {df.shape}")
        return df
    except FileNotFoundError as e:
        logger.error(f"Customers CSV not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Error extracting customers: {e}")
        raise

def extract_products() -> pd.DataFrame:
    """Extracts product data from CSV."""
    logger.info(f"Extracting products from {PRODUCTS_CSV}...")
    try:
        df = pd.read_csv(PRODUCTS_CSV)
        logger.info(f"Successfully extracted products. Raw shape: {df.shape}")
        return df
    except FileNotFoundError as e:
        logger.error(f"Products CSV not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Error extracting products: {e}")
        raise

def extract_orders() -> pd.DataFrame:
    """Extracts orders data from CSV."""
    logger.info(f"Extracting orders from {ORDERS_CSV}...")
    try:
        df = pd.read_csv(ORDERS_CSV)
        logger.info(f"Successfully extracted orders. Raw shape: {df.shape}")
        return df
    except FileNotFoundError as e:
        logger.error(f"Orders CSV not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Error extracting orders: {e}")
        raise

def extract_order_items() -> pd.DataFrame:
    """Extracts order items data from CSV."""
    logger.info(f"Extracting order items from {ORDER_ITEMS_CSV}...")
    try:
        df = pd.read_csv(ORDER_ITEMS_CSV)
        logger.info(f"Successfully extracted order items. Raw shape: {df.shape}")
        return df
    except FileNotFoundError as e:
        logger.error(f"Order items CSV not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Error extracting order items: {e}")
        raise

def extract_all():
    """Helper to run all extraction functions and return dataframes."""
    customers_df = extract_customers()
    products_df = extract_products()
    orders_df = extract_orders()
    order_items_df = extract_order_items()
    return customers_df, products_df, orders_df, order_items_df
