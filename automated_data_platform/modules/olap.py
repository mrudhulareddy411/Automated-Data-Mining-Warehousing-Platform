import pandas as pd
from sqlalchemy import text
from database.db import engine

def execute_olap_rollup(level='month'):
    """
    Roll-up: Daily sales to monthly and yearly sales.
    level: 'year', 'quarter', or 'month'
    """
    if level == 'year':
        query = text("""
        SELECT 
            dt.year,
            COUNT(f.sales_id) as total_transactions,
            ROUND(SUM(f.sales_amount), 2) as total_sales,
            ROUND(SUM(f.profit), 2) as total_profit,
            SUM(f.quantity) as total_quantity
        FROM fact_sales f
        JOIN dim_time dt ON f.time_id = dt.time_id
        GROUP BY dt.year
        ORDER BY dt.year
        """)
    elif level == 'quarter':
        query = text("""
        SELECT 
            dt.year,
            dt.quarter,
            COUNT(f.sales_id) as total_transactions,
            ROUND(SUM(f.sales_amount), 2) as total_sales,
            ROUND(SUM(f.profit), 2) as total_profit,
            SUM(f.quantity) as total_quantity
        FROM fact_sales f
        JOIN dim_time dt ON f.time_id = dt.time_id
        GROUP BY dt.year, dt.quarter
        ORDER BY dt.year, dt.quarter
        """)
    else:
        query = text("""
        SELECT 
            dt.year,
            dt.quarter,
            dt.month,
            COUNT(f.sales_id) as total_transactions,
            ROUND(SUM(f.sales_amount), 2) as total_sales,
            ROUND(SUM(f.profit), 2) as total_profit,
            SUM(f.quantity) as total_quantity
        FROM fact_sales f
        JOIN dim_time dt ON f.time_id = dt.time_id
        GROUP BY dt.year, dt.quarter, dt.month
        ORDER BY dt.year, dt.month
        """)
        
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    return df.to_dict(orient='records')

def execute_olap_drilldown(year=None, quarter=None, month=None):
    """
    Drill-down: Yearly sales to quarterly, monthly, and daily sales.
    Allows navigating down granular time hierarchy.
    """
    where_clauses = []
    params = {}
    if year:
        where_clauses.append("dt.year = :year")
        params['year'] = int(year)
    if quarter:
        where_clauses.append("dt.quarter = :quarter")
        params['quarter'] = int(quarter)
    if month:
        where_clauses.append("dt.month = :month")
        params['month'] = int(month)
        
    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    
    if month:
        group_by = "dt.date, dt.day"
        select_clause = "dt.date, dt.day"
        order_clause = "dt.day ASC"
    elif quarter:
        group_by = "dt.year, dt.month"
        select_clause = "dt.year, dt.month"
        order_clause = "dt.month ASC"
    elif year:
        group_by = "dt.year, dt.quarter"
        select_clause = "dt.year, dt.quarter"
        order_clause = "dt.quarter ASC"
    else:
        group_by = "dt.year"
        select_clause = "dt.year"
        order_clause = "dt.year ASC"
        
    query_str = f"""
    SELECT 
        {select_clause},
        COUNT(f.sales_id) as total_transactions,
        ROUND(SUM(f.sales_amount), 2) as total_sales,
        ROUND(SUM(f.profit), 2) as total_profit,
        SUM(f.quantity) as total_quantity
    FROM fact_sales f
    JOIN dim_time dt ON f.time_id = dt.time_id
    {where_sql}
    GROUP BY {group_by}
    ORDER BY {order_clause}
    """
    query = text(query_str)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df.to_dict(orient='records')

def execute_olap_slice(dimension='category', value=None):
    """
    Slice: Filter data using ONE single dimension.
    e.g. dimension='category', value='Technology'
    or dimension='region', value='West'
    """
    dim_map = {
        'category': ('dp.category', 'dim_product dp ON f.product_id = dp.product_id', 'dp.subcategory'),
        'region': ('dr.region_name', 'dim_region dr ON f.region_id = dr.region_id', 'dr.state'),
        'segment': ('dc.segment', 'dim_customer dc ON f.customer_id = dc.customer_id', 'dc.customer_name'),
        'year': ('dt.year', 'dim_time dt ON f.time_id = dt.time_id', 'dt.quarter')
    }
    
    dim_field, join_sql, sub_group = dim_map.get(dimension.lower(), dim_map['category'])
    
    where_sql = f"WHERE {dim_field} = :val" if value else ""
    params = {'val': value} if value else {}
    
    query_str = f"""
    SELECT 
        {dim_field} AS slice_dimension,
        {sub_group} AS secondary_dimension,
        COUNT(f.sales_id) as total_transactions,
        ROUND(SUM(f.sales_amount), 2) as total_sales,
        ROUND(SUM(f.profit), 2) as total_profit,
        SUM(f.quantity) as total_quantity
    FROM fact_sales f
    JOIN {join_sql}
    {where_sql}
    GROUP BY {dim_field}, {sub_group}
    ORDER BY total_sales DESC
    LIMIT 100
    """
    query = text(query_str)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df.to_dict(orient='records')

def execute_olap_dice(filters=None):
    """
    Dice: Filter data across MULTIPLE dimensions simultaneously.
    filters can include: category, region, year, segment.
    """
    filters = filters or {}
    where_clauses = []
    params = {}
    
    if filters.get('category'):
        where_clauses.append("dp.category = :category")
        params['category'] = filters['category']
    if filters.get('region'):
        where_clauses.append("dr.region_name = :region")
        params['region'] = filters['region']
    if filters.get('year'):
        where_clauses.append("dt.year = :year")
        params['year'] = int(filters['year'])
    if filters.get('segment'):
        where_clauses.append("dc.segment = :segment")
        params['segment'] = filters['segment']
        
    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    
    query_str = f"""
    SELECT 
        dp.category,
        dr.region_name as region,
        dt.year,
        dc.segment,
        COUNT(f.sales_id) as total_transactions,
        ROUND(SUM(f.sales_amount), 2) as total_sales,
        ROUND(SUM(f.profit), 2) as total_profit,
        ROUND(AVG(f.sales_amount), 2) as avg_sales
    FROM fact_sales f
    JOIN dim_product dp ON f.product_id = dp.product_id
    JOIN dim_region dr ON f.region_id = dr.region_id
    JOIN dim_time dt ON f.time_id = dt.time_id
    JOIN dim_customer dc ON f.customer_id = dc.customer_id
    {where_sql}
    GROUP BY dp.category, dr.region_name, dt.year, dc.segment
    ORDER BY total_sales DESC
    LIMIT 200
    """
    query = text(query_str)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df.to_dict(orient='records')

def execute_olap_pivot(row_dim='category', col_dim='region', measure='sales_amount'):
    """
    Pivot: Rotate axes to view multidimensional aggregates in a cross-tabulated matrix.
    row_dim: 'category', 'region', 'segment', 'year'
    col_dim: 'region', 'category', 'year', 'segment'
    measure: 'sales_amount', 'profit', 'quantity'
    """
    field_map = {
        'category': 'dp.category',
        'subcategory': 'dp.subcategory',
        'region': 'dr.region_name',
        'segment': 'dc.segment',
        'year': 'dt.year'
    }
    
    r_field = field_map.get(row_dim.lower(), 'dp.category')
    c_field = field_map.get(col_dim.lower(), 'dr.region_name')
    
    measure_field = 'f.sales_amount'
    if measure == 'profit':
        measure_field = 'f.profit'
    elif measure == 'quantity':
        measure_field = 'f.quantity'

    query = text(f"""
    SELECT 
        {r_field} as row_axis,
        {c_field} as col_axis,
        ROUND(SUM({measure_field}), 2) as metric_val
    FROM fact_sales f
    JOIN dim_product dp ON f.product_id = dp.product_id
    JOIN dim_region dr ON f.region_id = dr.region_id
    JOIN dim_time dt ON f.time_id = dt.time_id
    JOIN dim_customer dc ON f.customer_id = dc.customer_id
    GROUP BY {r_field}, {c_field}
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
        
    if df.empty:
        return {'rows': [], 'cols': [], 'data': []}
        
    pivot_df = df.pivot(index='row_axis', columns='col_axis', values='metric_val').fillna(0)
    
    rows = list(pivot_df.index)
    cols = list(pivot_df.columns)
    matrix = []
    for r in rows:
        row_vals = {'_row': str(r)}
        for c in cols:
            row_vals[str(c)] = round(float(pivot_df.loc[r, c]), 2)
        matrix.append(row_vals)
        
    return {
        'row_name': row_dim.capitalize(),
        'col_name': col_dim.capitalize(),
        'columns': [str(c) for c in cols],
        'matrix': matrix
    }
