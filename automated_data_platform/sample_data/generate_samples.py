import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_retail_dataset(output_path=None, num_records=5200):
    """
    Generates a realistic synthetic Retail Sales dataset containing >= 5,000 records.
    Fields:
    - Order_ID
    - Order_Date
    - Customer_ID
    - Customer_Name
    - Product_ID
    - Product_Name
    - Category
    - Subcategory
    - Region
    - State
    - Quantity
    - Sales
    - Profit
    Note: Clearly identified as synthetic demonstration data for academic capstone.
    """
    random.seed(42)
    np.random.seed(42)

    categories = {
        'Technology': {
            'Phones': ['Apple iPhone 14', 'Samsung Galaxy S22', 'Google Pixel 7', 'OnePlus 11', 'Xiaomi Pro'],
            'Laptops': ['Dell XPS 15', 'Apple MacBook Air', 'HP Spectre x360', 'Lenovo ThinkPad', 'Asus ZenBook'],
            'Accessories': ['Logitech Wireless Mouse', 'Mechanical Keyboard', 'USB-C Docking Hub', 'Sony WH-1000XM4', 'Anker PowerBank']
        },
        'Furniture': {
            'Chairs': ['Herman Miller Aeron', 'Ergonomic Mesh Chair', 'Executive Leather Chair', 'Drafting Stool', 'Gaming Chair'],
            'Tables': ['Standing Desk Adjustable', 'Conference Wood Table', 'Dining Table 6-Seater', 'Coffee Table Oak', 'Corner Workstation'],
            'Bookcases': ['Classic 5-Shelf Bookcase', 'Modular Cube Storage', 'Wall Mount Shelf', 'Solid Pine Bookshelf', 'Steel Frame Rack']
        },
        'Office Supplies': {
            'Paper': ['Multipurpose Copy Paper', 'Premium Inkjet Paper', 'Legal Ruled Pad', 'Color Cardstock', 'Photo Glossy Paper'],
            'Binders': ['Heavy Duty 3-Ring Binder', 'Presentation Binder', 'Expanding File Folder', 'Zippered Ring Binder', 'Clear Sheet Protectors'],
            'Storage': ['Stackable Storage Bins', 'File Cabinet 2-Drawer', 'Desktop Document Tray', 'Lockable Storage Box', 'Heavy Duty Plastic Tote'],
            'Art': ['Professional Sketch Markers', 'Color Pencil Set 72-pc', 'Watercolor Palette Kit', 'Acrylic Paint Tubes', 'Calligraphy Pen Set']
        }
    }

    regions = {
        'North': ['New York', 'New Jersey', 'Pennsylvania', 'Massachusetts', 'Ohio'],
        'South': ['Florida', 'North Carolina', 'Georgia', 'Virginia', 'Tennessee'],
        'East': ['Maryland', 'Delaware', 'Connecticut', 'Maine', 'Rhode Island'],
        'West': ['California', 'Washington', 'Oregon', 'Colorado', 'Arizona'],
        'Central': ['Texas', 'Illinois', 'Michigan', 'Indiana', 'Wisconsin']
    }

    first_names = ['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda', 'William', 'Elizabeth',
                   'David', 'Barbara', 'Richard', 'Susan', 'Joseph', 'Jessica', 'Thomas', 'Sarah', 'Charles', 'Karen',
                   'Christopher', 'Nancy', 'Daniel', 'Lisa', 'Matthew', 'Betty', 'Anthony', 'Margaret', 'Mark', 'Sandra',
                   'Donald', 'Ashley', 'Steven', 'Kimberly', 'Paul', 'Emily', 'Andrew', 'Donna', 'Joshua', 'Michelle']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                  'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin',
                  'Lee', 'Perez', 'Thompson', 'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson']

    segments = ['Consumer', 'Corporate', 'Home Office']

    # Generate customer pool (300 distinct customers)
    customers = []
    for i in range(1, 301):
        cid = f"CUST-{i:04d}"
        cname = f"{random.choice(first_names)} {random.choice(last_names)}"
        cseg = random.choice(segments)
        customers.append((cid, cname, cseg))

    # Generate product pool
    products = []
    pid_counter = 1
    for cat, subcats in categories.items():
        for subcat, item_list in subcats.items():
            for item in item_list:
                pid = f"PROD-{pid_counter:04d}"
                products.append((pid, item, cat, subcat))
                pid_counter += 1

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2025, 12, 31)
    days_range = (end_date - start_date).days

    records = []
    for i in range(1, num_records + 1):
        order_id = f"ORD-{2023 + (i % 3)}-{100000 + i}"
        order_date = start_date + timedelta(days=random.randint(0, days_range))
        order_date_str = order_date.strftime('%Y-%m-%d')
        
        cust = random.choice(customers)
        prod = random.choice(products)
        region = random.choice(list(regions.keys()))
        state = random.choice(regions[region])
        
        quantity = random.randint(1, 10)
        
        # Realistic price scale based on category
        if prod[2] == 'Technology':
            base_price = random.uniform(80.0, 950.0)
            margin = random.uniform(0.15, 0.45)
        elif prod[2] == 'Furniture':
            base_price = random.uniform(50.0, 600.0)
            margin = random.uniform(-0.10, 0.35)  # furniture can occasionally have discounting/negative margins
        else:
            base_price = random.uniform(8.0, 120.0)
            margin = random.uniform(0.10, 0.50)

        sales = round(base_price * quantity, 2)
        profit = round(sales * margin, 2)

        records.append({
            'Order_ID': order_id,
            'Order_Date': order_date_str,
            'Customer_ID': cust[0],
            'Customer_Name': cust[1],
            'Customer_Segment': cust[2],
            'Product_ID': prod[0],
            'Product_Name': prod[1],
            'Category': prod[2],
            'Subcategory': prod[3],
            'Region': region,
            'State': state,
            'Quantity': quantity,
            'Sales': sales,
            'Profit': profit
        })

    df = pd.DataFrame(records)
    
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"[OK] Generated {len(df)} synthetic retail records at: {output_path}")

    return df

if __name__ == '__main__':
    from config import Config
    csv_target = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
    generate_retail_dataset(csv_target, num_records=5200)
