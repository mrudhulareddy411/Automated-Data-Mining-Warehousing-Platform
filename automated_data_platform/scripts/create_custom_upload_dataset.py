import os
import random
import pandas as pd
from datetime import datetime, timedelta

def create_external_test_datasets():
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'sample_data'))
    os.makedirs(output_dir, exist_ok=True)
    random.seed(99)

    # 1. Electronics Store Sales CSV (Contains Missing Values & Duplicates to test Cleaning/ETL)
    categories = ['Audio & Headphones', 'Computers & Tablets', 'Smartphones', 'Smart Home', 'Wearables']
    subcats = {
        'Audio & Headphones': ['Wireless Earbuds', 'Noise Cancelling Headphones', 'Bluetooth Speaker'],
        'Computers & Tablets': ['Gaming Laptop', 'Business Tablet', 'External SSD 1TB'],
        'Smartphones': ['Flagship Phone', 'Budget Smartphone', 'Phone Case & Charger'],
        'Smart Home': ['Smart Light Bulb', 'Security Camera', 'Voice Assistant Hub'],
        'Wearables': ['Fitness Tracker', 'Smartwatch Pro', 'Sports Band']
    }
    regions = ['North Zone', 'South Zone', 'East Zone', 'West Zone', 'Central Zone']
    states = {
        'North Zone': 'Delhi', 'South Zone': 'Karnataka', 'East Zone': 'West Bengal',
        'West Zone': 'Maharashtra', 'Central Zone': 'Madhya Pradesh'
    }

    records = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(1, 1201):
        cat = random.choice(categories)
        sub = random.choice(subcats[cat])
        reg = random.choice(regions)
        qty = random.randint(1, 8)
        base_price = random.uniform(500.0, 45000.0)
        sales = round(qty * base_price, 2)
        profit = round(sales * random.uniform(-0.05, 0.35), 2)

        # Inject some realistic dirty data (nulls)
        cust_id = f"CUST-IN-{random.randint(100, 350)}"
        cust_name = f"Client {cust_id.split('-')[-1]}"
        if i % 35 == 0:
            sales = None # missing value test
        if i % 50 == 0:
            profit = None # missing value test

        records.append({
            'Order_ID': f"ELEC-2024-{1000 + i}",
            'Order_Date': (start_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d'),
            'Customer_ID': cust_id,
            'Customer_Name': cust_name,
            'Customer_Segment': random.choice(['Individual', 'Small Business', 'Enterprise']),
            'Product_ID': f"PROD-ELEC-{random.randint(10, 80)}",
            'Product_Name': sub,
            'Category': cat,
            'Subcategory': sub,
            'Region': reg,
            'State': states[reg],
            'Quantity': qty,
            'Sales': sales,
            'Profit': profit
        })

    # Add 15 duplicate rows to explicitly test duplicate detection and removal
    for d in range(15):
        records.append(records[d].copy())

    df_elec = pd.DataFrame(records)
    csv_path = os.path.join(output_dir, 'electronics_sales_upload.csv')
    df_elec.to_csv(csv_path, index=False)
    print(f"[OK] Generated custom upload test file: {csv_path} ({len(df_elec)} rows with deliberate nulls and duplicates)")

    # 2. Excel format dataset (.xlsx) to test Excel upload
    xlsx_path = os.path.join(output_dir, 'electronics_sales_upload.xlsx')
    df_elec.head(600).to_excel(xlsx_path, index=False)
    print(f"[OK] Generated custom Excel test file: {xlsx_path} (600 rows)")

if __name__ == '__main__':
    create_external_test_datasets()
