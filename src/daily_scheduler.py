import schedule
import time
from incremental_data_load import IncrementalDataLoader
from production_pipeline import ProductionPipeline
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('daily_scheduler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def daily_job():
    """Daily job to load new data and refresh pipeline"""
    logging.info("Starting daily scheduled job...")
    
    # Step 1: Load incremental data
    loader = IncrementalDataLoader()
    load_success = loader.run_incremental_load()
    
    if load_success:
        # Step 2: Refresh pipeline
        pipeline = ProductionPipeline()
        pipeline_success = pipeline.run_production_pipeline()
        
        if pipeline_success:
            logging.info("Daily job completed successfully!")
        else:
            logging.error("Pipeline refresh failed!")
    else:
        logging.error("Incremental data load failed!")

# Schedule the job to run daily at 2:00 AM
schedule.every().day.at("02:00").do(daily_job)

logging.info("Daily scheduler started. Waiting for scheduled jobs...")
logging.info("Next run: Daily at 2:00 AM")

while True:
    schedule.run_pending()
    time.sleep(60)  # Check every minute