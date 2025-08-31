import unittest
import pandas as pd
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.etl_pipeline import COVIDDataETL

class TestCOVIDDataETL(unittest.TestCase):
    """
    Unit tests for the COVIDDataETL class.
    """

    def setUp(self):
        """
        Set up a temporary in-memory SQLite database for testing.
        """
        self.engine = create_engine('sqlite:///:memory:')
        self.etl = COVIDDataETL(engine=self.engine)

    @patch('app.etl_pipeline.requests.get')
    def test_extract_data_success(self, mock_get):
        """
        Test successful data extraction from the API.
        """
        mock_response = MagicMock()
        mock_response.json.return_value = [{"country": "Testland", "cases": 100}]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        data = self.etl.extract_data()
        self.assertIsNotNone(data)
        if data:
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]['country'], 'Testland')

    def test_transform_data_success(self):
        """
        Test successful data transformation.
        """
        raw_data = [{"country": "Testland", "cases": 100, "deaths": 10, "recovered": 80}]
        df = self.etl.transform_data(raw_data)
        self.assertIsInstance(df, pd.DataFrame)
        if df is not None:
            self.assertEqual(len(df), 1)
            self.assertIn('estimated_active', df.columns)
            self.assertEqual(df.iloc[0]['estimated_active'], 10)

    def test_load_data_success(self):
        """
        Test successful data loading into the database.
        """
        data = {'country': ['Testland'], 'country_code': ['TSL'], 'total_cases': [100],
                'today_cases': [10], 'total_deaths': [5], 'today_deaths': [1],
                'total_recovered': [80], 'estimated_active': [15], 'critical_cases': [2],
                'cases_per_million': [1000], 'deaths_per_million': [50], 'tests': [10000],
                'tests_per_million': [100000], 'population': [100000], 'continent': ['Testcontinent'],
                'last_updated': ['2023-01-01 12:00:00']}
        df = pd.DataFrame(data)
        
        # Adjust expected columns to match the test data
        self.etl.expected_columns = list(data.keys())
        
        success = self.etl.load_data(df, table_name="test_covid_data")
        self.assertTrue(success)

        # Verify data is in the database
        with self.engine.connect() as connection:
            result_df = pd.read_sql("SELECT * FROM test_covid_data", connection)
        self.assertEqual(len(result_df), 1)

if __name__ == '__main__':
    unittest.main()
