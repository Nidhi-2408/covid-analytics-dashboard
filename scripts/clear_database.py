import sys
import os
from sqlalchemy import create_engine, inspect, text

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils import get_database_connection_string

def clear_database(table_name: str = "covid_global_data"):
    """
    Connects to the database and drops the specified table if it exists.
    """
    try:
        connection_string = get_database_connection_string()
        engine = create_engine(connection_string)
        
        inspector = inspect(engine)
        
        if inspector.has_table(table_name):
            print(f"Table '{table_name}' found. Dropping it...")
            with engine.connect() as connection:
                connection.execute(text(f"DROP TABLE {table_name}"))
            print(f"Table '{table_name}' dropped successfully.")
        else:
            print(f"Table '{table_name}' does not exist. Nothing to do.")
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    clear_database()
