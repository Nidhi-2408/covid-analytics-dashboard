import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.etl_pipeline import COVIDDataETL

def main():
    """
    Main function to run the ETL pipeline.
    """
    print("Starting ETL pipeline from script...")
    etl = COVIDDataETL()
    success = etl.run_pipeline()
    if success:
        print("ETL pipeline completed successfully.")
    else:
        print("ETL pipeline failed.")

if __name__ == "__main__":
    main()
