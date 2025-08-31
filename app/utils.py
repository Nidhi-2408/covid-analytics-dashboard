import os
import pandas as pd
import logging

# Set up logging
logger = logging.getLogger(__name__)

def get_database_connection_string() -> str:
    """
    Get the database connection string.
    For this project, we use a simple SQLite database.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Define the path to the data directory
    data_dir = os.path.join(project_root, "data")
    
    # Create the data directory if it doesn't exist
    os.makedirs(data_dir, exist_ok=True)
    
    # Define the path to the SQLite database file
    db_path = os.path.join(data_dir, "covid_variants.db")
    
    # Return the SQLite connection string
    return f"sqlite:///{db_path}"

def validate_dataframe(df: pd.DataFrame, expected_columns: list) -> bool:
    if df is None or df.empty:
        logger.error("DataFrame is empty or None.")
        return False
        
    # Check for missing columns
    missing_columns = [col for col in expected_columns if col not in df.columns]
    if missing_columns:
        logger.warning(f"Missing expected columns: {missing_columns}")
        
    # Check for unexpected columns
    extra_columns = [col for col in df.columns if col not in expected_columns]
    if extra_columns:
        logger.info(f"Found extra columns: {extra_columns}")
        
    # Check for duplicate rows
    if df.duplicated().any():
        logger.warning("Found duplicate rows in the DataFrame.")
        
    logger.info("DataFrame validation passed")
    return True
