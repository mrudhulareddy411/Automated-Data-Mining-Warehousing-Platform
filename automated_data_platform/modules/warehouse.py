import pandas as pd
import numpy as np
from datetime import datetime
from database.db import get_db_session, engine
from database.schema import init_db, DimTime, DimProduct, DimCustomer, DimRegion, FactSales
from sqlalchemy import func

def load_warehouse_from_df(df, clear_existing=True, custom_mappings=None):
    """
    Transforms and loads any tabular dataset DataFrame into the Star-Schema Data Warehouse.
    Star Schema Tables:
    - Dim_Time (Time_ID, Date, Day, Month, Quarter, Year)
    - Dim_Product (Product_ID, Product_Name, Category, Subcategory)
    - Dim_Customer (Customer_ID, Customer_Name, Segment)
    - Dim_Region (Region_ID, Region_Name, State, Country)
    - Fact_Sales (Sales_ID, Time_ID, Product_ID, Customer_ID, Region_ID, Quantity, Sales_Amount, Profit)
    """
    init_db()
    session = get_db_session()
    audit = {}
    custom_mappings = custom_mappings or {}

    try:
        # Also persist the exact original cleaned dataset table directly in SQLite
        # This guarantees any uploaded dataset can be queried and inspected in its exact raw schema
        with engine.connect() as conn:
            df.to_sql('warehouse_dataset_raw', con=engine, if_exists='replace', index=False)
            
        if clear_existing:
            session.query(FactSales).delete()
            session.query(DimTime).delete()
            session.query(DimProduct).delete()
            session.query(DimCustomer).delete()
            session.query(DimRegion).delete()
            session.commit()

        # Normalize column names in DF
        col_map = {c.lower(): c for c in df.columns}
        
        # Helper to get column regardless of exact case
        def get_col(candidates, override=None):
            if override and override in df.columns:
                return override
            for cand in candidates:
                if cand.lower() in col_map:
                    return col_map[cand.lower()]
            return None

        # Smart, comprehensive column resolution across Retail, Healthcare, Banking, Text, or Custom datasets
        c_order_date = get_col(['order_date', 'date', 'invoicedate', 'admission_date', 'timestamp', 'time', 'transaction_date'], custom_mappings.get('order_date'))
        c_prod_id = get_col(['product_id', 'productid', 'item_id', 'service_id', 'diagnosis', 'item_code'], custom_mappings.get('product_id'))
        c_prod_name = get_col(['product_name', 'productname', 'description', 'item_name', 'department', 'treatment', 'text', 'title', 'item'], custom_mappings.get('product_name'))
        c_category = get_col(['category', 'product_category', 'department', 'dept', 'service_type', 'class', 'label', 'type', 'genre'], custom_mappings.get('category'))
        c_subcategory = get_col(['subcategory', 'sub_category', 'sub_department', 'diagnosis', 'specialty', 'sub_type', 'group'], custom_mappings.get('subcategory'))
        c_cust_id = get_col(['customer_id', 'customerid', 'patient_id', 'client_id', 'user_id', 'account_id'], custom_mappings.get('customer_id'))
        c_cust_name = get_col(['customer_name', 'customername', 'patient_name', 'client_name', 'user_name', 'name'], custom_mappings.get('customer_name'))
        c_segment = get_col(['customer_segment', 'segment', 'customersegment', 'gender', 'tier', 'user_type', 'group'], custom_mappings.get('segment'))
        c_region = get_col(['region', 'region_name', 'hospital_branch', 'branch', 'city', 'zone', 'territory', 'location'], custom_mappings.get('region'))
        c_state = get_col(['state', 'province', 'city', 'country'], custom_mappings.get('state'))
        c_quantity = get_col(['quantity', 'qty', 'units', 'length_of_stay_days', 'count', 'items', 'freq', 'num_exclamation_marks'], custom_mappings.get('quantity'))
        c_sales = get_col(['sales', 'sales_amount', 'amount', 'revenue', 'treatment_cost', 'cost', 'total', 'bill', 'price', 'val', 'word_freq_free'], custom_mappings.get('sales'))
        c_profit = get_col(['profit', 'margin', 'insurance_covered', 'net_profit', 'gain', 'net', 'word_freq_win'], custom_mappings.get('profit'))

        # Fallbacks for missing columns in generic data (generate realistic varied attributes from available columns)
        if not c_order_date:
            df['Order_Date'] = '2024-01-01'
            c_order_date = 'Order_Date'
        if not c_prod_id:
            # If there is a categorical or object column, use it as product
            text_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()
            if text_cols:
                df['Product_ID'] = 'ITEM-' + df[text_cols[0]].astype(str).str[:15]
            else:
                df['Product_ID'] = 'PROD-' + (df.index % 25 + 1).astype(str)
            c_prod_id = 'Product_ID'
        if not c_prod_name:
            if c_category and c_category in df.columns:
                df['Product_Name'] = df[c_category].astype(str) + ' Item'
            else:
                df['Product_Name'] = 'Standard Item ' + (df.index % 10 + 1).astype(str)
            c_prod_name = 'Product_Name'
        if not c_category:
            # Check if any categorical column exists (like 'class', 'label', 'gender')
            obj_cols = df.select_dtypes(include=['object']).columns.tolist()
            if obj_cols:
                c_category = obj_cols[0]
            else:
                df['Category'] = 'Category-' + ((df.index % 4) + 1).astype(str)
                c_category = 'Category'
        if not c_subcategory:
            df['Subcategory'] = df[c_category].astype(str)
            c_subcategory = 'Subcategory'
        if not c_cust_id:
            df['Customer_ID'] = 'ID-' + ((df.index % 30) + 1).astype(str)
            c_cust_id = 'Customer_ID'
        if not c_cust_name:
            df['Customer_Name'] = 'Account ' + df[c_cust_id].astype(str)
            c_cust_name = 'Customer_Name'
        if not c_segment:
            df['Customer_Segment'] = 'Standard'
            c_segment = 'Customer_Segment'
        if not c_region:
            df['Region'] = 'Zone-' + ((df.index % 5) + 1).astype(str)
            c_region = 'Region'
        if not c_state:
            df['State'] = df[c_region].astype(str) + ' Area'
            c_state = 'State'
        if not c_quantity:
            # Pick a small numerical column if available
            num_cols = df.select_dtypes(include=['number']).columns.tolist()
            if num_cols:
                df['Quantity'] = df[num_cols[0]].abs().round().astype(int).clip(1, 20)
            else:
                df['Quantity'] = (df.index % 5) + 1
            c_quantity = 'Quantity'
        if not c_sales:
            num_cols = df.select_dtypes(include=['number']).columns.tolist()
            if len(num_cols) >= 2:
                df['Sales'] = df[num_cols[1]].abs().round(2)
            elif len(num_cols) == 1:
                df['Sales'] = (df[num_cols[0]].abs() * 100.0).round(2)
            else:
                df['Sales'] = ((df.index % 50 + 1) * 250.0).round(2)
            c_sales = 'Sales'
        if not c_profit:
            df['Profit'] = (df[c_sales] * 0.22).round(2)
            c_profit = 'Profit'

        # 1. Dim_Customer
        cust_df = df[[c_cust_id, c_cust_name, c_segment]].drop_duplicates(subset=[c_cust_id])
        for _, row in cust_df.iterrows():
            cust = DimCustomer(
                customer_id=str(row[c_cust_id]),
                customer_name=str(row[c_cust_name]),
                segment=str(row[c_segment])
            )
            session.merge(cust)
        session.commit()
        audit['customers_loaded'] = len(cust_df)

        # 2. Dim_Product
        prod_df = df[[c_prod_id, c_prod_name, c_category, c_subcategory]].drop_duplicates(subset=[c_prod_id])
        for _, row in prod_df.iterrows():
            prod = DimProduct(
                product_id=str(row[c_prod_id]),
                product_name=str(row[c_prod_name]),
                category=str(row[c_category]),
                subcategory=str(row[c_subcategory])
            )
            session.merge(prod)
        session.commit()
        audit['products_loaded'] = len(prod_df)

        # 3. Dim_Region
        region_df = df[[c_region, c_state]].drop_duplicates()
        region_map = {} # (region, state) -> region_id
        for _, row in region_df.iterrows():
            reg = DimRegion(
                region_name=str(row[c_region]),
                state=str(row[c_state]),
                country='United States'
            )
            session.add(reg)
            session.flush() # populate auto-increment id
            region_map[(str(row[c_region]), str(row[c_state]))] = reg.region_id
        session.commit()
        audit['regions_loaded'] = len(region_df)

        # 4. Dim_Time
        # Convert date column safely
        df['_parsed_date'] = pd.to_datetime(df[c_order_date], errors='coerce').fillna(pd.Timestamp('2024-01-01'))
        unique_dates = df['_parsed_date'].drop_duplicates()
        time_map = {} # date_str -> time_id
        for dt in unique_dates:
            dt_str = dt.strftime('%Y-%m-%d')
            t_obj = DimTime(
                date=dt_str,
                day=int(dt.day),
                month=int(dt.month),
                quarter=int((dt.month - 1) // 3 + 1),
                year=int(dt.year)
            )
            session.add(t_obj)
            session.flush()
            time_map[dt_str] = t_obj.time_id
        session.commit()
        audit['time_dimensions_loaded'] = len(unique_dates)

        # 5. Fact_Sales
        fact_objects = []
        for _, row in df.iterrows():
            dt_str = row['_parsed_date'].strftime('%Y-%m-%d')
            t_id = time_map.get(dt_str)
            reg_id = region_map.get((str(row[c_region]), str(row[c_state])))
            
            fact = FactSales(
                time_id=t_id,
                product_id=str(row[c_prod_id]),
                customer_id=str(row[c_cust_id]),
                region_id=reg_id,
                quantity=int(row[c_quantity]) if pd.notna(row[c_quantity]) else 1,
                sales_amount=float(row[c_sales]) if pd.notna(row[c_sales]) else 0.0,
                profit=float(row[c_profit]) if pd.notna(row[c_profit]) else 0.0
            )
            fact_objects.append(fact)
            
            if len(fact_objects) >= 1000:
                session.bulk_save_objects(fact_objects)
                session.commit()
                fact_objects = []
                
        if fact_objects:
            session.bulk_save_objects(fact_objects)
            session.commit()
            
        audit['facts_loaded'] = len(df)
        audit['status'] = 'SUCCESS'

        # Infer business domain title from columns
        cols_lower = [c.lower() for c in df.columns]
        if any(h in cols_lower for h in ['patient_id', 'admission_date', 'treatment_cost', 'diagnosis', 'hospital_branch']):
            domain_schema = {
                'domain_name': 'Healthcare & Hospital Analytics',
                'fact_title': 'Fact_Hospital_Admissions',
                'fact_pk': 'admission_id',
                'dim_time_title': 'Dim_Admission_Time',
                'dim_product_title': 'Dim_Department_Service',
                'dim_product_id': 'department_id',
                'dim_product_name': 'diagnosis / service',
                'dim_customer_title': 'Dim_Patient',
                'dim_customer_id': 'patient_id',
                'dim_customer_name': 'patient_name',
                'dim_customer_segment': 'gender / demographic',
                'dim_region_title': 'Dim_Hospital_Branch',
                'dim_region_name': 'hospital_branch',
                'dim_region_state': 'city',
                'measure_qty': 'length_of_stay_days',
                'measure_sales': 'treatment_cost',
                'measure_profit': 'insurance_covered'
            }
        elif any(b in cols_lower for b in ['account_id', 'loan', 'balance', 'credit', 'interest']):
            domain_schema = {
                'domain_name': 'Banking & Financial Analytics',
                'fact_title': 'Fact_Transactions',
                'fact_pk': 'transaction_id',
                'dim_time_title': 'Dim_Posting_Time',
                'dim_product_title': 'Dim_Financial_Product',
                'dim_product_id': 'product_code',
                'dim_product_name': 'product_type',
                'dim_customer_title': 'Dim_Account_Holder',
                'dim_customer_id': 'account_id',
                'dim_customer_name': 'holder_name',
                'dim_customer_segment': 'credit_tier',
                'dim_region_title': 'Dim_Branch_Territory',
                'dim_region_name': 'bank_branch',
                'dim_region_state': 'city',
                'measure_qty': 'transaction_count',
                'measure_sales': 'transaction_amount',
                'measure_profit': 'fee_revenue'
            }
        elif any(s in cols_lower for s in ['word_freq', 'spam', 'ham', 'label_num']):
            domain_schema = {
                'domain_name': 'Message & Document Classification',
                'fact_title': 'Fact_Document_Occurrences',
                'fact_pk': 'occurrence_id',
                'dim_time_title': 'Dim_Processing_Time',
                'dim_product_title': 'Dim_Classification_Category',
                'dim_product_id': 'class_id',
                'dim_product_name': 'class_label',
                'dim_customer_title': 'Dim_Document_Source',
                'dim_customer_id': 'document_id',
                'dim_customer_name': 'document_name',
                'dim_customer_segment': 'category_group',
                'dim_region_title': 'Dim_Corpus_Zone',
                'dim_region_name': 'zone_name',
                'dim_region_state': 'cluster_area',
                'measure_qty': 'frequency_count',
                'measure_sales': 'word_score',
                'measure_profit': 'confidence_weight'
            }
        else:
            domain_schema = {
                'domain_name': 'Retail & Enterprise Sales',
                'fact_title': 'Fact_Sales',
                'fact_pk': 'sales_id',
                'dim_time_title': 'Dim_Time',
                'dim_product_title': 'Dim_Product',
                'dim_product_id': 'product_id',
                'dim_product_name': 'product_name, category, subcategory',
                'dim_customer_title': 'Dim_Customer',
                'dim_customer_id': 'customer_id',
                'dim_customer_name': 'customer_name, segment',
                'dim_region_title': 'Dim_Region',
                'dim_region_name': 'region_name, state, country',
                'measure_qty': 'quantity',
                'measure_sales': 'sales_amount',
                'measure_profit': 'profit'
            }

        audit['domain_schema'] = domain_schema
        audit['column_mapping_used'] = {
            'order_date': c_order_date,
            'product_id': c_prod_id,
            'product_name': c_prod_name,
            'category': c_category,
            'subcategory': c_subcategory,
            'customer_id': c_cust_id,
            'customer_name': c_cust_name,
            'customer_segment': c_segment,
            'region': c_region,
            'state': c_state,
            'quantity': c_quantity,
            'sales_amount': c_sales,
            'profit': c_profit
        }
        return audit

    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def get_warehouse_stats():
    """Returns row counts and metadata for each dimension and fact table."""
    session = get_db_session()
    try:
        fact_count = session.query(FactSales).count()
        time_count = session.query(DimTime).count()
        prod_count = session.query(DimProduct).count()
        cust_count = session.query(DimCustomer).count()
        reg_count = session.query(DimRegion).count()
        
        # Total measures
        metrics = session.query(
            func.sum(FactSales.sales_amount),
            func.sum(FactSales.profit),
            func.sum(FactSales.quantity)
        ).first()
        
        total_sales = round(float(metrics[0] or 0), 2)
        total_profit = round(float(metrics[1] or 0), 2)
        total_quantity = int(metrics[2] or 0)
        
        return {
            'fact_sales': fact_count,
            'dim_time': time_count,
            'dim_product': prod_count,
            'dim_customer': cust_count,
            'dim_region': reg_count,
            'total_sales': total_sales,
            'total_profit': total_profit,
            'total_quantity': total_quantity
        }
    finally:
        session.close()

def query_warehouse_table(table_name, limit=50):
    """Fetches records from a specific warehouse table for viewing."""
    conn = engine.connect()
    try:
        valid_tables = ['fact_sales', 'dim_time', 'dim_product', 'dim_customer', 'dim_region', 'warehouse_dataset_raw']
        if table_name.lower() not in valid_tables:
            raise ValueError(f"Invalid table: {table_name}")
        df = pd.read_sql(f"SELECT * FROM {table_name.lower()} LIMIT {int(limit)}", conn)
        return df.to_dict(orient='records')
    finally:
        conn.close()
