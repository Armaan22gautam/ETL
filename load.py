import mysql.connector
from sqlalchemy import create_engine, text
import pandas as pd
from config import DATABASE_URL, DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
from logger import logger

def get_mysql_connection():
    """Returns a direct connection to MySQL server using mysql.connector."""
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD
    )

def create_database_if_not_exists():
    """Creates the target database if it does not already exist."""
    logger.info(f"Checking if database '{DB_NAME}' exists...")
    conn = None
    cursor = None
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        logger.info(f"Database '{DB_NAME}' is ready.")
    except Exception as e:
        logger.error(f"Error creating database: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def setup_schema_and_views(engine):
    """Creates tables with constraints and creates the analytics views."""
    logger.info("Setting up database schema (tables and views)...")
    
    # We will drop tables in reverse dependency order to avoid foreign key errors
    drop_order_items = "DROP TABLE IF EXISTS order_items;"
    drop_orders = "DROP TABLE IF EXISTS orders;"
    drop_products = "DROP TABLE IF EXISTS products;"
    drop_customers = "DROP TABLE IF EXISTS customers;"
    
    create_customers = """
    CREATE TABLE customers (
        customer_id VARCHAR(50) PRIMARY KEY,
        customer_name VARCHAR(150) NOT NULL,
        city VARCHAR(100),
        state VARCHAR(50)
    );
    """
    
    create_products = """
    CREATE TABLE products (
        product_id VARCHAR(50) PRIMARY KEY,
        product_name VARCHAR(150) NOT NULL,
        category VARCHAR(100),
        price DECIMAL(10, 2) NOT NULL
    );
    """
    
    create_orders = """
    CREATE TABLE orders (
        order_id VARCHAR(50) PRIMARY KEY,
        customer_id VARCHAR(50),
        order_date DATETIME NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
    );
    """
    
    create_order_items = """
    CREATE TABLE order_items (
        order_item_id VARCHAR(50) PRIMARY KEY,
        order_id VARCHAR(50),
        product_id VARCHAR(50),
        quantity INT NOT NULL,
        total_price DECIMAL(12, 2) NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
    );
    """
    
    create_sales_view = """
    CREATE OR REPLACE VIEW sales AS
    SELECT 
        oi.order_item_id,
        oi.order_id,
        o.customer_id,
        c.customer_name,
        c.city,
        c.state,
        oi.product_id,
        p.product_name,
        p.category,
        p.price,
        oi.quantity,
        oi.total_price,
        o.order_date
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p ON oi.product_id = p.product_id;
    """

    with engine.begin() as conn:
        logger.info("Dropping existing tables and views if they exist...")
        conn.execute(text("DROP VIEW IF EXISTS sales;"))
        conn.execute(text(drop_order_items))
        conn.execute(text(drop_orders))
        conn.execute(text(drop_products))
        conn.execute(text(drop_customers))
        
        logger.info("Creating tables...")
        conn.execute(text(create_customers))
        conn.execute(text(create_products))
        conn.execute(text(create_orders))
        conn.execute(text(create_order_items))
        
        logger.info("Re-creating unified sales view...")
        conn.execute(text(create_sales_view))
        
    logger.info("Database schema and views setup completed successfully.")

def load_data(clean_cust, clean_prod, clean_ord, clean_items):
    """Loads cleaned dataframes into the MySQL database tables."""
    create_database_if_not_exists()
    
    logger.info(f"Connecting to database via SQLAlchemy engine...")
    engine = create_engine(DATABASE_URL)
    
    try:
        # 1. Setup the Schema (Recreate empty tables to ensure correct constraints)
        setup_schema_and_views(engine)
        
        # 2. Ingest Dataframes into MySQL
        logger.info("Loading cleaned customers into MySQL...")
        clean_cust.to_sql(name="customers", con=engine, if_exists="append", index=False)
        logger.info(f"Loaded {len(clean_cust)} rows into 'customers'.")
        
        logger.info("Loading cleaned products into MySQL...")
        clean_prod.to_sql(name="products", con=engine, if_exists="append", index=False)
        logger.info(f"Loaded {len(clean_prod)} rows into 'products'.")
        
        logger.info("Loading cleaned orders into MySQL...")
        clean_ord.to_sql(name="orders", con=engine, if_exists="append", index=False)
        logger.info(f"Loaded {len(clean_ord)} rows into 'orders'.")
        
        logger.info("Loading cleaned order items into MySQL...")
        clean_items.to_sql(name="order_items", con=engine, if_exists="append", index=False)
        logger.info(f"Loaded {len(clean_items)} rows into 'order_items'.")
        
        logger.info("ETL pipeline successfully loaded all tables.")
        
    except Exception as e:
        logger.error(f"Failed to load data into MySQL: {e}")
        raise
    finally:
        engine.dispose()
        logger.info("Database engine connection closed.")
