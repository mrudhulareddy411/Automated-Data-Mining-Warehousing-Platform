import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from modules.olap import execute_olap_rollup, execute_olap_drilldown, execute_olap_slice, execute_olap_dice, execute_olap_pivot

class TestOLAP(unittest.TestCase):
    def test_rollup(self):
        yearly = execute_olap_rollup(level='year')
        self.assertIsInstance(yearly, list)
        self.assertGreater(len(yearly), 0)
        self.assertIn('total_sales', yearly[0])

        monthly = execute_olap_rollup(level='month')
        self.assertIsInstance(monthly, list)
        self.assertGreater(len(monthly), 0)

    def test_drilldown(self):
        dd_data = execute_olap_drilldown(year=2024, quarter=1)
        self.assertIsInstance(dd_data, list)
        self.assertGreater(len(dd_data), 0)

    def test_slice(self):
        slice_res = execute_olap_slice(dimension='category', value='Technology')
        self.assertIsInstance(slice_res, list)
        self.assertGreater(len(slice_res), 0)

    def test_dice(self):
        dice_res = execute_olap_dice(filters={'category': 'Technology', 'region': 'West'})
        self.assertIsInstance(dice_res, list)
        self.assertGreater(len(dice_res), 0)

    def test_pivot(self):
        pivot_res = execute_olap_pivot(row_dim='category', col_dim='region', measure='sales_amount')
        self.assertIn('columns', pivot_res)
        self.assertIn('matrix', pivot_res)
        self.assertGreater(len(pivot_res['matrix']), 0)

if __name__ == '__main__':
    unittest.main()
