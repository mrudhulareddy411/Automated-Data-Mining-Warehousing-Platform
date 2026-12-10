import os
import sys
import io
import unittest
import pandas as pd
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app
from database.db import engine
from database.schema import init_db
from config import Config

class EndToEndSystemTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        cls.client = app.test_client()
        init_db()

    def test_01_upload_csv_dataset(self):
        """Step 1: Test CSV upload via POST /upload/file"""
        sample_path = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
        self.assertTrue(os.path.exists(sample_path), "Sample dataset retail_sales.csv must exist")

        with open(sample_path, 'rb') as f:
            file_bytes = f.read()
        
        data = {
            'dataset_file': (io.BytesIO(file_bytes), 'test_retail_upload.csv')
        }
        res = self.client.post('/upload/file', data=data, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(res.status_code, 200, "Upload route must return 200 on redirect to profiling")
        self.assertIn(b"Dataset Profiling Report", res.data)
        self.assertIn(b"5,200", res.data)

    def test_02_profile_dataset(self):
        """Step 2: Test GET /profiling page and verify content"""
        res = self.client.get('/profiling')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Total Records", res.data)
        self.assertIn(b"Column Schema", res.data)
        self.assertIn(b"Sales", res.data)
        self.assertIn(b"Profit", res.data)

    def test_03_execute_etl_and_clean(self):
        """Step 3: Execute ETL pipeline and load to warehouse"""
        data = {
            'missing_strategy': 'mean',
            'remove_dups': 'on',
            'encode_cats': 'on',
            'scale_numerics': 'on',
            'load_warehouse': 'on'
        }
        res = self.client.post('/etl/run', data=data, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"ETL transformation complete", res.data)
        self.assertIn(b"Transformation Log", res.data)

    def test_04_verify_warehouse_tables(self):
        """Step 4: Verify data integrity in Fact and Dimension tables"""
        with engine.connect() as conn:
            fact_df = pd.read_sql("SELECT * FROM fact_sales", conn)
            prod_df = pd.read_sql("SELECT * FROM dim_product", conn)
            cust_df = pd.read_sql("SELECT * FROM dim_customer", conn)
            reg_df = pd.read_sql("SELECT * FROM dim_region", conn)
            time_df = pd.read_sql("SELECT * FROM dim_time", conn)

        self.assertGreaterEqual(len(fact_df), 5000, "Fact table should have >= 5000 rows")
        self.assertGreater(len(prod_df), 0, "Dim Product should have records")
        self.assertGreater(len(cust_df), 0, "Dim Customer should have records")
        self.assertGreater(len(reg_df), 0, "Dim Region should have records")
        self.assertGreater(len(time_df), 0, "Dim Time should have records")

        # Check FK integrity
        self.assertTrue(set(fact_df['product_id']).issubset(set(prod_df['product_id'])), "All fact product_ids must exist in dim_product")
        self.assertTrue(set(fact_df['customer_id']).issubset(set(cust_df['customer_id'])), "All fact customer_ids must exist in dim_customer")
        self.assertTrue(set(fact_df['region_id']).issubset(set(reg_df['region_id'])), "All fact region_ids must exist in dim_region")
        self.assertTrue(set(fact_df['time_id']).issubset(set(time_df['time_id'])), "All fact time_ids must exist in dim_time")

    def test_05_run_kmeans_clustering(self):
        """Step 5: Run K-Means clustering algorithm"""
        data = {
            'n_clusters': '3',
            'features': ['Sales', 'Profit', 'Quantity']
        }
        res = self.client.post('/mining/clustering/run', data=data, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"K-Means clustering completed with k=3", res.data)
        self.assertIn(b"Silhouette Coefficient", res.data)
        self.assertIn(b"Elbow Method Curve", res.data)

    def test_06_run_classification_models(self):
        """Step 6: Run Decision Tree and Random Forest models"""
        data = {
            'target_col': 'Category',
            'test_size': '0.25'
        }
        res = self.client.post('/mining/classification/run', data=data, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Decision Tree", res.data)
        self.assertIn(b"Random Forest", res.data)
        self.assertIn(b"Accuracy", res.data)
        self.assertIn(b"Confusion Matrix", res.data)

    def test_07_run_apriori_association_mining(self):
        """Step 7: Run Apriori association rule mining"""
        data = {
            'min_support': '0.05',
            'min_confidence': '0.1',
            'min_lift': '0.8'
        }
        res = self.client.post('/mining/association/run', data=data, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Extracted", res.data)
        self.assertIn(b"Antecedent (If Bought)", res.data)
        self.assertIn(b"Consequent (Also Bought)", res.data)

    def test_08_olap_operations(self):
        """Step 8: Test all 5 OLAP operations (Roll-up, Drill-down, Slice, Dice, Pivot)"""
        # Roll-up
        res_ru = self.client.get('/olap?op=rollup&level=year')
        self.assertEqual(res_ru.status_code, 200)
        self.assertIn(b"Yearly Roll-up", res_ru.data)

        # Drill-down
        res_dd = self.client.get('/olap?op=drilldown&dd_year=2024&dd_quarter=1')
        self.assertEqual(res_dd.status_code, 200)
        self.assertIn(b"Drill-down", res_dd.data)

        # Slice
        res_sl = self.client.get('/olap?op=slice&slice_dim=category')
        self.assertEqual(res_sl.status_code, 200)
        self.assertIn(b"Slice by Category", res_sl.data)

        # Dice
        res_dc = self.client.get('/olap?op=dice&dice_cat=Technology&dice_reg=West')
        self.assertEqual(res_dc.status_code, 200)
        self.assertIn(b"Dice Operation", res_dc.data)

        # Pivot
        res_pv = self.client.get('/olap?op=pivot&p_row=category&p_col=region&p_measure=sales_amount')
        self.assertEqual(res_pv.status_code, 200)
        self.assertIn(b"Pivot Operation", res_pv.data)

    def test_09_verify_dashboard_accuracy(self):
        """Step 9: Verify dashboard values against database query results"""
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 200)

        # Query database directly
        with engine.connect() as conn:
            db_kpis = pd.read_sql("""
                SELECT 
                    COUNT(f.sales_id) as total_orders,
                    COUNT(DISTINCT f.customer_id) as total_customers,
                    ROUND(SUM(f.sales_amount), 2) as total_sales,
                    ROUND(SUM(f.profit), 2) as total_profit,
                    ROUND(AVG(f.sales_amount), 2) as avg_order_value
                FROM fact_sales f
            """, conn).iloc[0].to_dict()

        # Check that total sales and profit from DB are rendered in the HTML with INR (₹)
        sales_str = f"₹{db_kpis['total_sales']:,.2f}"
        profit_str = f"₹{db_kpis['total_profit']:,.2f}"
        orders_str = f"{int(db_kpis['total_orders']):,}"
        cust_str = f"{int(db_kpis['total_customers']):,}"

        self.assertIn(sales_str.encode('utf-8'), res.data, f"Rendered HTML must contain actual database sales in INR: {sales_str}")
        self.assertIn(profit_str.encode('utf-8'), res.data, f"Rendered HTML must contain actual database profit in INR: {profit_str}")
        self.assertIn(orders_str.encode('utf-8'), res.data, f"Rendered HTML must contain actual database orders: {orders_str}")
        self.assertIn(cust_str.encode('utf-8'), res.data, f"Rendered HTML must contain actual database customers: {cust_str}")

    def test_10_export_csv_and_pdf(self):
        """Step 10: Verify CSV and PDF export endpoints"""
        # CSV Export
        res_csv = self.client.get('/export/warehouse/csv')
        self.assertEqual(res_csv.status_code, 200)
        self.assertEqual(res_csv.mimetype, 'text/csv')
        self.assertGreater(len(res_csv.data), 100000, "Exported CSV should be sizable (>100KB)")
        self.assertIn(b"sales_id", res_csv.data)
        self.assertIn(b"sales_amount", res_csv.data)

        # PDF Export
        res_pdf = self.client.get('/export/pdf')
        self.assertEqual(res_pdf.status_code, 200)
        self.assertEqual(res_pdf.mimetype, 'application/pdf')
        self.assertTrue(res_pdf.data.startswith(b'%PDF'), "Exported file must have PDF header signature")
        self.assertGreater(len(res_pdf.data), 2000, "Exported PDF should be valid document size")

if __name__ == '__main__':
    unittest.main()
