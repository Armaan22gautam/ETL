import pandas as pd
from logger import logger

def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the customers DataFrame."""
    logger.info("Cleaning customers...")
    initial_rows = len(df)
    
    # 1. Drop rows with missing critical keys (customer_id)
    df = df.dropna(subset=["customer_id"])
    df = df[df["customer_id"].astype(str).str.strip() != ""]
    
    # 2. Drop duplicates
    df = df.drop_duplicates(subset=["customer_id"])
    
    # 3. Handle NULL values in non-critical columns
    df["customer_name"] = df["customer_name"].fillna("Unknown").astype(str).str.strip()
    df["city"] = df["city"].fillna("Unknown").astype(str).str.strip()
    df["state"] = df["state"].fillna("Unknown").astype(str).str.strip()
    
    final_rows = len(df)
    logger.info(f"Customers cleaning complete. Rows: {initial_rows} -> {final_rows} (Dropped: {initial_rows - final_rows})")
    return df

def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the products DataFrame."""
    logger.info("Cleaning products...")
    initial_rows = len(df)
    
    # 1. Drop rows with missing critical keys (product_id)
    df = df.dropna(subset=["product_id"])
    df = df[df["product_id"].astype(str).str.strip() != ""]
    
    # 2. Drop duplicates
    df = df.drop_duplicates(subset=["product_id"])
    
    # 3. Handle NULL / invalid prices
    # Convert to numeric, errors='coerce' turns non-numeric values to NaN
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["price"])
    df = df[df["price"] > 0]  # Remove negative/zero prices
    
    # 4. Handle NULL values in non-critical columns
    df["product_name"] = df["product_name"].fillna("Unknown").astype(str).str.strip()
    df["category"] = df["category"].fillna("Unknown").astype(str).str.strip()
    
    final_rows = len(df)
    logger.info(f"Products cleaning complete. Rows: {initial_rows} -> {final_rows} (Dropped: {initial_rows - final_rows})")
    return df

def clean_orders(df: pd.DataFrame, clean_customers_df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the orders DataFrame and validates customer referential integrity."""
    logger.info("Cleaning orders...")
    initial_rows = len(df)
    
    # 1. Drop rows with missing critical keys (order_id, customer_id)
    df = df.dropna(subset=["order_id", "customer_id"])
    df = df[(df["order_id"].astype(str).str.strip() != "") & (df["customer_id"].astype(str).str.strip() != "")]
    
    # 2. Drop duplicates
    df = df.drop_duplicates(subset=["order_id"])
    
    # 3. Convert dates and handle NULL/invalid dates
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_date"])
    
    # 4. Referential Integrity: customer_id must exist in customers
    valid_customer_ids = clean_customers_df["customer_id"].tolist()
    df = df[df["customer_id"].isin(valid_customer_ids)]
    
    final_rows = len(df)
    logger.info(f"Orders cleaning complete. Rows: {initial_rows} -> {final_rows} (Dropped: {initial_rows - final_rows})")
    return df

def clean_order_items(df: pd.DataFrame, clean_orders_df: pd.DataFrame, clean_products_df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the order_items DataFrame, computes total_price, and validates referential integrity."""
    logger.info("Cleaning order items...")
    initial_rows = len(df)
    
    # 1. Drop rows with missing critical keys
    df = df.dropna(subset=["order_item_id", "order_id", "product_id"])
    df = df[(df["order_item_id"].astype(str).str.strip() != "") & 
            (df["order_id"].astype(str).str.strip() != "") & 
            (df["product_id"].astype(str).str.strip() != "")]
    
    # 2. Drop duplicates
    df = df.drop_duplicates(subset=["order_item_id"])
    
    # 3. Handle NULL / invalid quantities
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df = df.dropna(subset=["quantity"])
    df["quantity"] = df["quantity"].astype(int)
    df = df[df["quantity"] > 0]  # Remove negative/zero quantities
    
    # 4. Referential Integrity: order_id must exist in orders, product_id must exist in products
    valid_order_ids = clean_orders_df["order_id"].tolist()
    valid_product_ids = clean_products_df["product_id"].tolist()
    
    df = df[df["order_id"].isin(valid_order_ids)]
    df = df[df["product_id"].isin(valid_product_ids)]
    
    # 5. Calculate total_price: total_price = quantity * price
    # Merge with products to get price
    df = df.merge(clean_products_df[["product_id", "price"]], on="product_id", how="inner")
    df["total_price"] = df["quantity"] * df["price"]
    
    # Select original order_item columns plus total_price
    df = df[["order_item_id", "order_id", "product_id", "quantity", "total_price"]]
    
    final_rows = len(df)
    logger.info(f"Order items cleaning complete. Rows: {initial_rows} -> {final_rows} (Dropped: {initial_rows - final_rows})")
    return df

def transform_all(customers_df, products_df, orders_df, order_items_df):
    """Orchestrates the transformation steps for all datasets."""
    clean_cust = clean_customers(customers_df)
    clean_prod = clean_products(products_df)
    clean_ord = clean_orders(orders_df, clean_cust)
    clean_items = clean_order_items(order_items_df, clean_ord, clean_prod)
    return clean_cust, clean_prod, clean_ord, clean_items
