import os
import random
import pandas as pd
from datetime import datetime, timedelta

def generate_sample_downloads():
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'sample_data'))
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    # 1. Retail & Superstore Sales Dataset (1,000 rows)
    superstore_path = os.path.join(out_dir, 'superstore_sales_sample.csv')
    categories = {
        'Technology': ['Phones', 'Laptops', 'Accessories'],
        'Furniture': ['Chairs', 'Tables', 'Bookcases'],
        'Office Supplies': ['Paper', 'Binders', 'Storage', 'Art']
    }
    regions = {'North': 'Delhi', 'South': 'Karnataka', 'East': 'West Bengal', 'West': 'Maharashtra', 'Central': 'Madhya Pradesh'}
    
    rows = []
    base_date = datetime(2024, 1, 1)
    for i in range(1, 1001):
        cat = random.choice(list(categories.keys()))
        subcat = random.choice(categories[cat])
        reg = random.choice(list(regions.keys()))
        qty = random.randint(1, 8)
        price = round(random.uniform(250.0, 18500.0), 2)
        sales = round(qty * price, 2)
        profit = round(sales * random.uniform(0.08, 0.35), 2)
        dt = (base_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d')
        
        rows.append({
            'Order_ID': f"ORD-{2024}-{10000 + i}",
            'Order_Date': dt,
            'Customer_ID': f"CUST-{random.randint(101, 350)}",
            'Customer_Name': f"Customer {random.randint(1, 250)}",
            'Customer_Segment': random.choice(['Consumer', 'Corporate', 'Home Office']),
            'Product_ID': f"PROD-{cat[:3].upper()}-{random.randint(10, 99)}",
            'Product_Name': f"{subcat} Model {random.randint(1, 9)}",
            'Category': cat,
            'Subcategory': subcat,
            'Region': reg,
            'State': regions[reg],
            'Quantity': qty,
            'Sales': sales,
            'Profit': profit
        })
    pd.DataFrame(rows).to_csv(superstore_path, index=False)
    print(f"[OK] Generated {superstore_path} (1000 rows)")

    # 2. Healthcare & Patient Analytics Dataset (800 rows)
    health_path = os.path.join(out_dir, 'healthcare_hospital_admissions.csv')
    health_rows = []
    h_depts = ['Cardiology', 'Neurology', 'Orthopedics', 'Pediatrics', 'Oncology', 'Emergency']
    for i in range(1, 801):
        dept = random.choice(h_depts)
        days = random.randint(1, 14)
        base_cost = random.uniform(5000.0, 85000.0)
        bill = round(days * base_cost, 2)
        h_rows = {
            'Patient_ID': f"PAT-{2024}-{5000 + i}",
            'Admission_Date': (base_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d'),
            'Patient_Name': f"Patient {i}",
            'Age': random.randint(18, 85),
            'Gender': random.choice(['Male', 'Female']),
            'Department': dept,
            'Diagnosis': f"{dept} Condition Type-{random.randint(1, 4)}",
            'Hospital_Branch': random.choice(['Metro Apollo', 'Fortis City', 'Manipal Care', 'Max Healthcare']),
            'City': random.choice(['Mumbai', 'Bengaluru', 'Delhi', 'Hyderabad', 'Chennai']),
            'Length_of_Stay_Days': days,
            'Treatment_Cost': bill,
            'Insurance_Covered': round(bill * random.uniform(0.5, 0.9), 2)
        }
        health_rows.append(h_rows)
    pd.DataFrame(health_rows).to_csv(health_path, index=False)
    print(f"[OK] Generated {health_path} (800 rows)")

    # 3. E-Commerce Order Transactions (Excel format)
    ecom_path = os.path.join(out_dir, 'ecommerce_orders_sample.xlsx')
    pd.DataFrame(rows[:500]).to_excel(ecom_path, index=False)
    print(f"[OK] Generated {ecom_path} (500 rows Excel)")

if __name__ == '__main__':
    generate_sample_downloads()
