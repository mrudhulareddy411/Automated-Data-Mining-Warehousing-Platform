import unittest
import os
import sys
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from modules.etl import execute_etl
from modules.profiling import generate_profile
from config import Config

class TestETL(unittest.TestCase):
    def setUp(self):
        # Create a mock dataframe with duplicates and missing values
        self.df = pd.DataFrame({
            'Order_ID': ['ORD1', 'ORD2', 'ORD2', 'ORD3', 'ORD4'],
            'Category': ['Tech', 'Furniture', 'Furniture', 'Tech', None],
            'Sales': [100.0, 200.0, 200.0, np.nan, 50.0],
            'Profit': [20.0, 40.0, 40.0, 10.0, np.nan]
        })

    def test_profiling(self):
        profile = generate_profile(self.df)
        self.assertEqual(profile['total_rows'], 5)
        self.assertEqual(profile['total_cols'], 4)
        self.assertEqual(profile['duplicate_rows'], 1)
        self.assertIn('Sales', profile['numerical_cols'])

    def test_etl_cleaning(self):
        res = execute_etl(self.df, missing_strategy='mean', remove_dups=True, encode_cats=True)
        self.assertTrue(res['success'])
        self.assertEqual(res['initial_rows'], 5)
        self.assertEqual(res['final_rows'], 4)  # 1 duplicate removed
        cleaned = pd.read_csv(res['saved_path'])
        self.assertEqual(cleaned['Sales'].isna().sum(), 0)  # null imputed

if __name__ == '__main__':
    unittest.main()
