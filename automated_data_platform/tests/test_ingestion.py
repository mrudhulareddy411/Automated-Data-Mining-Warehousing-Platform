import unittest
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from modules.ingestion import allowed_file, load_dataset
from config import Config

class TestIngestion(unittest.TestCase):
    def test_allowed_file(self):
        self.assertTrue(allowed_file('dataset.csv'))
        self.assertTrue(allowed_file('sales.xlsx'))
        self.assertTrue(allowed_file('data.xls'))
        self.assertFalse(allowed_file('script.py'))
        self.assertFalse(allowed_file('malicious.exe'))

    def test_load_sample_csv(self):
        sample_path = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
        self.assertTrue(os.path.exists(sample_path), "Sample dataset retail_sales.csv should exist")
        df = load_dataset(sample_path)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreaterEqual(len(df), 5000)
        self.assertIn('Sales', df.columns)
        self.assertIn('Profit', df.columns)

if __name__ == '__main__':
    unittest.main()
