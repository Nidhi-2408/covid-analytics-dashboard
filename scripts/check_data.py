import sys
import os
import pandas as pd
from sqlalchemy import create_engine

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils import get_database_connection_string

def check_data(table_name: str = "covid_global_data"):
    """
    Connects to the database and prints the first 5 rows of the specified table.
    """
    try:
        connection_string = get_database_connection_string()
        engine = create_engine(connection_string)
        
        print(f"Attempting to connect to the database and read from table '{table_name}'...")
        
        query = f"SELECT * FROM {table_name} LIMIT 5"
        df = pd.read_sql(query, engine)
        
        if not df.empty:
            print(f"Successfully retrieved data from '{table_name}':")
            print(df)
        else:
            print(f"No data found in table '{table_name}'.")
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    check_data()
