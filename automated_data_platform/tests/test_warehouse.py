import unittest
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.schema import init_db
from modules.warehouse import load_warehouse_from_df, get_warehouse_stats, query_warehouse_table
from config import Config

class TestWarehouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        sample_path = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
        cls.df = pd.read_csv(sample_path)

    def test_warehouse_loading_and_relations(self):
        audit = load_warehouse_from_df(self.df)
        self.assertEqual(audit['status'], 'SUCCESS')
        self.assertGreater(audit['facts_loaded'], 5000)
        self.assertGreater(audit['products_loaded'], 0)
        self.assertGreater(audit['customers_loaded'], 0)
        self.assertGreater(audit['regions_loaded'], 0)

        stats = get_warehouse_stats()
        self.assertEqual(stats['fact_sales'], len(self.df))
        self.assertGreater(stats['total_sales'], 0)
        self.assertGreater(stats['total_profit'], 0)

        fact_records = query_warehouse_table('fact_sales', limit=10)
        self.assertEqual(len(fact_records), 10)
        self.assertIn('sales_amount', fact_records[0])

if __name__ == '__main__':
    unittest.main()
