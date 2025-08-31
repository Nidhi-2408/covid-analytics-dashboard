import requests
import pandas as pd
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy import create_engine
from app.utils import get_database_connection_string, validate_dataframe

# Set up logging - crucial for monitoring and debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class COVIDDataETL:
    # An ETL pipeline for COVID-19 data.

    def __init__(self, engine=None):
        """
        Initialize the ETL pipeline with an optional database engine.
        If no engine is provided, a new one will be created.
        """
        # Using a reliable, working COVID-19 API endpoint
        self.api_url = "https://disease.sh/v3/covid-19/countries"
        
        # Define expected columns for data validation
        self.expected_columns = [
            'country', 'country_code', 'total_cases', 'today_cases', 'total_deaths',
            'today_deaths', 'total_recovered', 'estimated_active', 'critical_cases',
            'cases_per_million', 'deaths_per_million', 'tests', 'tests_per_million',
            'population', 'continent', 'last_updated'
        ]
        
        # Use the provided engine or create a new one
        if engine:
            self.engine = engine
        else:
            connection_string = get_database_connection_string()
            self.engine = create_engine(connection_string)

    def extract_data(self) -> Optional[List[Dict[str, Any]]]:
        """
        Extract raw COVID-19 data from the API.
        
        Returns:
            Optional[Dict]: Raw JSON data from API or None if extraction fails
            
        Why this method is important:
        - Handles network errors gracefully
        - Includes proper timeout to prevent hanging
        - Uses headers to avoid being blocked (simulates a real browser)
        - Provides detailed logging for monitoring
        """
        try:
            logger.info(f"Extracting data from API: {self.api_url}")
            
            # Set headers to mimic a real browser - prevents API blocking
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # Make API request with timeout to prevent infinite waiting
            response = requests.get(self.api_url, headers=headers, timeout=30)
            response.raise_for_status()  # Raises exception for bad status codes (404, 500, etc.)
            
            data = response.json()
            logger.info(f"Successfully extracted data for {len(data)} countries")
            return data
            
        except requests.exceptions.RequestException as e:
            # Handle specific HTTP errors
            logger.error(f" API request failed: {e}")
            return None
        except Exception as e:
            # Handle any other unexpected errors
            logger.error(f"Unexpected error during extraction: {e}")
            return None

    def transform_data(self, raw_data: List[Dict[str, Any]]) -> Optional[pd.DataFrame]:
        try:
            if not raw_data:
                logger.warning("No data to transform")
                return None
            
            logger.info("Starting data transformation...")
            
            # Create a list to hold our transformed records
            transformed_records = []
            
            for country_data in raw_data:
                total_cases = country_data.get('cases', 0)
                total_recovered = country_data.get('recovered', 0)
                total_deaths = country_data.get('deaths', 0)
                # Calculate more reliable metrics
                record = {
                    'country': country_data.get('country', 'Unknown'),
                    'country_code': country_data.get('countryInfo', {}).get('iso3', ''),
                    'total_cases': total_cases,
                    'today_cases': country_data.get('todayCases', 0),
                    'total_deaths': total_deaths,
                    'today_deaths': country_data.get('todayDeaths', 0),
                    'total_recovered': total_recovered,
                    'estimated_active': max(0, total_cases - total_recovered - total_deaths),
                    'critical_cases': country_data.get('critical', 0),
                    'cases_per_million': country_data.get('casesPerOneMillion', 0),
                    'deaths_per_million': country_data.get('deathsPerOneMillion', 0),
                    'tests': country_data.get('tests', 0),
                    'tests_per_million': country_data.get('testsPerOneMillion', 0),
                    'population': country_data.get('population', 0),
                    'continent': country_data.get('continent', 'Unknown'),
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    # Add data quality flags
                    'recovery_data_quality': 'good' if total_recovered > 0 else 'poor',
                    'estimated_active_ratio': (max(0, total_cases - total_recovered - total_deaths) / total_cases * 100) if total_cases > 0 else 0
                }
                transformed_records.append(record)
            
            # Create DataFrame
            df = pd.DataFrame(transformed_records)
            
            # Convert numeric columns
            numeric_columns = ['total_cases', 'today_cases', 'total_deaths', 'today_deaths', 
                            'total_recovered', 'estimated_active', 'critical_cases',
                            'cases_per_million', 'deaths_per_million', 'tests', 
                            'tests_per_million', 'population', 'estimated_active_ratio']
            
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
            logger.info(f"Transformed {len(df)} country records successfully")
            return df
            
        except Exception as e:
            logger.error(f"Transformation failed: {e}")
            return None

    def load_data(self, df: pd.DataFrame, table_name: str = "covid_global_data") -> bool:
        try:
            if not validate_dataframe(df, self.expected_columns):
                logger.error("Data validation failed - aborting load")
                return False

            logger.info(f"Loading data into table: {table_name} using pandas.to_sql")

            # Use pandas to_sql for robust and efficient loading
            # if_exists='replace' will drop the table if it exists and create a new one.
            df.to_sql(
                table_name,
                self.engine,
                if_exists='replace',
                index=False,
                chunksize=1000  # Insert data in chunks for better memory management
            )

            logger.info(f"Successfully loaded {len(df)} records into {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"Load operation failed: {e}")
            return False

    def run_pipeline(self) -> bool:
        """
        Execute the complete ETL pipeline end-to-end.
        Returns:
            bool: True if pipeline completed successfully, False otherwise
        """
        logger.info("🚀 Starting COVID-19 Data ETL Pipeline")
        
        # EXTRACT phase
        logger.info("📥 Phase 1: Extracting data from API...")
        raw_data = self.extract_data()
        if not raw_data:
            logger.error("Extraction failed - stopping pipeline")
            return False
        
        # TRANSFORM phase  
        logger.info("🔧 Phase 2: Transforming data...")
        transformed_data = self.transform_data(raw_data)
        if transformed_data is None or transformed_data.empty:
            logger.error("Transformation failed - stopping pipeline")
            return False
        
        # LOAD phase
        logger.info("Phase 3: Loading data to database...")
        success = self.load_data(transformed_data)
        
        if success:
            logger.info("ETL Pipeline completed successfully!")
        else:
            logger.error("ETL Pipeline failed!")
        
        return success

# For running the pipeline directly from this file
if __name__ == "__main__":
    """
    This allows the script to be run directly from the command line:
    python app/etl_pipeline.py
    """
    etl = COVIDDataETL()
    success = etl.run_pipeline()
    # Return appropriate exit code (0 = success, 1 = failure)
    # This is important for automation and scheduling
    exit(0 if success else 1)
