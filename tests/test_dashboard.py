import unittest
from unittest.mock import patch
import pandas as pd
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import dashboard

class TestDashboard(unittest.TestCase):
    """
    Unit tests for the Streamlit dashboard.
    """

    @patch('app.dashboard.load_data')
    def test_dashboard_loads_without_error(self, mock_load_data):
        """
        Test that the dashboard script can be run without raising exceptions.
        """
        # Mock the data loading to prevent actual database calls
        mock_df = pd.DataFrame({
            'country': ['Testland'], 'country_code': ['TSL'], 'total_cases': [100],
            'total_deaths': [5], 'estimated_active': [15], 'continent': ['Testcontinent'],
            'cases_per_million': [1000], 'population': [100000]
        })
        mock_load_data.return_value = mock_df
        try:
            dashboard.main()
        except Exception as e:
            self.fail(f"Dashboard script failed to run with error: {e}")

if __name__ == '__main__':
    unittest.main()
