# src/performance_optimizer.py
import snowflake.connector
import logging
import time
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

class PerformanceOptimizer:
    def __init__(self, conn):
        self.conn = conn
        self.performance_metrics = {}
    
    def analyze_table_clustering(self):
        """Analyze and suggest clustering keys for large tables"""
        logging.info("🔍 Analyzing Table Clustering...")
        
        tables_to_analyze = [
            "DISH_ANALYTICS.RAW.GA_SESSIONS", 
            "DISH_ANALYTICS.STAGE.GA_SESSIONS_FLAT",
            "DISH_ANALYTICS.MARTS.CHANNEL_PERFORMANCE",
            "DISH_ANALYTICS.MARTS.DAILY_PERFORMANCE_SUMMARY",
            "DISH_ANALYTICS.MARTS.DEVICE_PERFORMANCE", 
            "DISH_ANALYTICS.MARTS.GEOGRAPHIC_PERFORMANCE"
        ]
        
        for table in tables_to_analyze:
            try:
                # Check if table exists and get row count
                query = f"""
                SELECT COUNT(*) as row_count
                FROM {table}
                """
                cursor = self.conn.cursor()
                cursor.execute(query)
                row_count = cursor.fetchone()[0]
                cursor.close()
                
                # Suggest clustering for large tables
                if row_count > 10000:
                    logging.info(f"📊 {table}: {row_count:,} rows - Consider adding clustering key")
                    # Suggest common clustering keys based on table type
                    if "DAILY" in table:
                        logging.info(f"   💡 Suggested clustering key: DATE")
                    elif "GEOGRAPHIC" in table:
                        logging.info(f"   💡 Suggested clustering key: COUNTRY")
                    elif "CHANNEL" in table:
                        logging.info(f"   💡 Suggested clustering key: CHANNEL")
                else:
                    logging.info(f"✅ {table}: {row_count:,} rows - Size is optimal")
                
            except Exception as e:
                logging.warning(f"⚠️ Could not analyze {table}: {e}")
    
    def check_query_performance(self):
        """Check performance of key mart table queries"""
        logging.info("\n⚡ Checking Query Performance...")
        
        test_queries = {
            "Daily_Performance_Query": """
                SELECT VISIT_DATE, TOTAL_DAILY_VISITS 
                FROM DISH_ANALYTICS.MARTS.DAILY_PERFORMANCE_SUMMARY
                WHERE VISIT_DATE >= CURRENT_DATE() - 30
                ORDER BY VISIT_DATE DESC
            """,
            "Channel_Performance_Query": """
                SELECT CHANNEL_GROUPING, TOTAL_SESSIONS, TOTAL_VISITS
                FROM DISH_ANALYTICS.MARTS.CHANNEL_PERFORMANCE 
                ORDER BY TOTAL_SESSIONS DESC
                LIMIT 10
            """,
            "Geographic_Query": """
                SELECT GEO_COUNTRY, TOTAL_SESSIONS, UNIQUE_BROWSERS
                FROM DISH_ANALYTICS.MARTS.GEOGRAPHIC_PERFORMANCE
                ORDER BY TOTAL_SESSIONS DESC
                LIMIT 5
            """
        }
        
        for query_name, query in test_queries.items():
            try:
                start_time = time.time()
                cursor = self.conn.cursor()
                cursor.execute(query)
                results = cursor.fetchall()
                execution_time = time.time() - start_time
                cursor.close()
                
                self.performance_metrics[query_name] = execution_time
                
                if execution_time < 1.0:
                    logging.info(f"✅ {query_name}: {execution_time:.2f}s - Excellent")
                elif execution_time < 5.0:
                    logging.info(f"⚠️ {query_name}: {execution_time:.2f}s - Acceptable")
                else:
                    logging.info(f"🐌 {query_name}: {execution_time:.2f}s - Needs Optimization")
                    
            except Exception as e:
                logging.error(f"❌ {query_name} failed: {e}")
    
    def suggest_warehouse_size(self):
        """Suggest warehouse size based on performance"""
        logging.info("\n🏭 Analyzing Warehouse Utilization...")
        
        try:
            # Get current warehouse info
            query = """
            SELECT CURRENT_WAREHOUSE(), CURRENT_WAREHOUSE_TYPE()
            """
            cursor = self.conn.cursor()
            cursor.execute(query)
            warehouse_info = cursor.fetchone()
            cursor.close()
            
            current_warehouse = warehouse_info[0]
            current_type = warehouse_info[1] if warehouse_info[1] else "Standard"
            
            logging.info(f"📦 Current Warehouse: {current_warehouse} ({current_type})")
            
            # Suggest optimizations based on query performance
            slow_queries = [k for k, v in self.performance_metrics.items() if v > 2.0]
            if slow_queries:
                logging.info(f"💡 Consider upgrading warehouse for better performance on: {', '.join(slow_queries)}")
            else:
                logging.info("✅ Warehouse size appears adequate for current workload")
                
        except Exception as e:
            logging.warning(f"⚠️ Could not analyze warehouse: {e}")
    
    def create_performance_indexes(self):
        """Suggest creating indexes for frequently queried columns"""
        logging.info("\n📈 Suggesting Performance Indexes...")
        
        index_suggestions = {
            "DISH_ANALYTICS.MARTS.DAILY_PERFORMANCE_SUMMARY": ["date"],
            "DISH_ANALYTICS.MARTS.CHANNEL_PERFORMANCE": ["channel", "sessions"],
            "DISH_ANALYTICS.MARTS.GEOGRAPHIC_PERFORMANCE": ["country", "sessions"],
            "DISH_ANALYTICS.MARTS.DEVICE_PERFORMANCE": ["browser", "device_type"]
        }
        
        for table, columns in index_suggestions.items():
            logging.info(f"💡 {table}: Consider indexes on {', '.join(columns)}")
    
    def generate_optimization_report(self):
        """Generate comprehensive optimization report"""
        logging.info("\n" + "="*60)
        logging.info("📊 PERFORMANCE OPTIMIZATION REPORT")
        logging.info("="*60)
        
        # Table clustering analysis
        self.analyze_table_clustering()
        
        # Query performance
        self.check_query_performance()
        
        # Warehouse suggestions
        self.suggest_warehouse_size()
        
        # Index suggestions
        self.create_performance_indexes()
        
        # Summary
        logging.info("\n🎯 OPTIMIZATION SUMMARY:")
        if self.performance_metrics:
            avg_query_time = sum(self.performance_metrics.values()) / len(self.performance_metrics)
            logging.info(f"   📊 Average Query Time: {avg_query_time:.2f}s")
            logging.info(f"   🔍 Slow Queries (>2s): {sum(1 for t in self.performance_metrics.values() if t > 2.0)}")
        logging.info("   💡 Review suggestions above for performance improvements")

def run_performance_optimization():
    """Main function to run performance optimization analysis"""
    try:
        # Use your existing SNOWFLAKE_CONFIG
        conn = snowflake.connector.connect(
            user=SNOWFLAKE_CONFIG['user'],
            password=SNOWFLAKE_CONFIG['password'],
            account=SNOWFLAKE_CONFIG['account'],
            warehouse=SNOWFLAKE_CONFIG['warehouse'],
            database=SNOWFLAKE_CONFIG['database'],
            schema=SNOWFLAKE_CONFIG['schema']
        )
        
        logging.info("✅ Connected to Snowflake using your existing config!")
        
        optimizer = PerformanceOptimizer(conn)
        optimizer.generate_optimization_report()
        
        conn.close()
        return True
        
    except Exception as e:
        logging.error(f"Performance optimization failed: {e}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    run_performance_optimization()