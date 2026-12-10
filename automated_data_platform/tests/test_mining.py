import unittest
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from modules.clustering import run_kmeans_clustering
from modules.classification import train_classification_models
from modules.association_rules import run_apriori_mining
from config import Config

class TestMining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sample_path = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
        cls.df = pd.read_csv(sample_path)

    def test_kmeans_clustering(self):
        res = run_kmeans_clustering(self.df, feature_cols=['Sales', 'Profit', 'Quantity'], n_clusters=3)
        self.assertEqual(res['status'], 'SUCCESS')
        self.assertEqual(res['n_clusters'], 3)
        self.assertEqual(len(res['cluster_profiles']), 3)
        self.assertIsNotNone(res['silhouette_score'])
        self.assertGreater(len(res['elbow_data']), 2)

    def test_classification_dt_and_rf(self):
        # Target: Category (Technology, Furniture, Office Supplies)
        res = train_classification_models(self.df, target_col='Category', test_size=0.25)
        self.assertIn('decision_tree', res)
        self.assertIn('random_forest', res)
        self.assertGreaterEqual(res['decision_tree']['accuracy'], 0.0)
        self.assertLessEqual(res['decision_tree']['accuracy'], 1.0)
        self.assertGreaterEqual(res['random_forest']['accuracy'], 0.0)
        self.assertLessEqual(res['random_forest']['accuracy'], 1.0)
        self.assertEqual(len(res['random_forest']['confusion_matrix']), len(res['classes']))

    def test_apriori_rules(self):
        res = run_apriori_mining(self.df, transaction_id_col='Customer_ID', item_col='Subcategory', min_support=0.05, min_confidence=0.1, min_lift=0.8)
        self.assertEqual(res['status'], 'SUCCESS')
        self.assertGreater(res['transaction_count'], 0)
        self.assertGreater(res['total_rules'], 0)
        self.assertIn('antecedents', res['rules'][0])
        self.assertIn('lift', res['rules'][0])

if __name__ == '__main__':
    unittest.main()
