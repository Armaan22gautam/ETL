import time
from extract import extract_all
from transform import transform_all
from load import load_data
from logger import logger

def run_pipeline():
    """Orchestrates the entire Retail Sales ETL pipeline."""
    start_time = time.time()
    logger.info("=========================================")
    logger.info("Starting Retail Sales ETL Pipeline")
    logger.info("=========================================")
    
    try:
        # Step 1: Extract
        logger.info("--- PHASE 1: EXTRACTION ---")
        cust_df, prod_df, ord_df, items_df = extract_all()
        
        # Step 2: Transform
        logger.info("--- PHASE 2: TRANSFORMATION ---")
        clean_cust, clean_prod, clean_ord, clean_items = transform_all(
            cust_df, prod_df, ord_df, items_df
        )
        
        # Step 3: Load
        logger.info("--- PHASE 3: LOADING ---")
        load_data(clean_cust, clean_prod, clean_ord, clean_items)
        
        elapsed_time = time.time() - start_time
        logger.info("=========================================")
        logger.info(f"ETL Pipeline completed successfully in {elapsed_time:.2f} seconds!")
        logger.info("=========================================")
        
    except Exception as e:
        elapsed_time = time.time() - start_time
        logger.critical("=========================================")
        logger.critical(f"ETL Pipeline FAILED after {elapsed_time:.2f} seconds.")
        logger.critical(f"Error details: {e}")
        logger.critical("=========================================")
        raise

if __name__ == "__main__":
    run_pipeline()
