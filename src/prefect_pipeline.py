# from prefect import flow, task
# from datetime import datetime
# import sys
# import os

# sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# from src.incremental_data_load import IncrementalDataLoader
# from src.production_pipeline import ProductionPipeline

# @task
# def run_incremental_load():
#     """Task to run incremental data load"""
#     print("🔄 Running incremental data load...")
#     loader = IncrementalDataLoader()
#     success = loader.run_incremental_load()
#     return success

# @task
# def run_production_pipeline():
#     """Task to run production pipeline"""
#     print("🏗️ Running production pipeline...")
#     pipeline = ProductionPipeline()
#     success = pipeline.run_production_pipeline()
#     return success

# @task
# def generate_monitoring_report():
#     """Task to generate monitoring report"""
#     print("📊 Generating monitoring report...")
#     from src.monitoring_dashboard import monitoring_dashboard
#     monitoring_dashboard()

# @flow(name="Snowflake Daily Pipeline")
# def snowflake_daily_pipeline():
#     """Main Prefect flow for daily Snowflake pipeline"""
#     print("🚀 STARTING SNOWFLAKE DAILY PIPELINE")
#     print("=" * 50)
    
#     start_time = datetime.now()
    
#     try:
#         # Step 1: Run incremental load
#         load_success = run_incremental_load()
        
#         if not load_success:
#             print("❌ Incremental load failed!")
#             return False
        
#         # Step 2: Run production pipeline
#         pipeline_success = run_production_pipeline()
        
#         if not pipeline_success:
#             print("❌ Production pipeline failed!")
#             return False
        
#         # Step 3: Generate monitoring report
#         generate_monitoring_report()
        
#         # Calculate duration
#         duration = (datetime.now() - start_time).total_seconds()
        
#         print("=" * 50)
#         print(f"✅ PIPELINE COMPLETED SUCCESSFULLY in {duration:.2f} seconds")
#         print("=" * 50)
        
#         return True
        
#     except Exception as e:
#         print(f"💥 Pipeline crashed: {e}")
#         return False

# if __name__ == "__main__":
#     # Run the flow
#     snowflake_daily_pipeline()