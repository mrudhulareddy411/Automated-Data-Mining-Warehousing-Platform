import os
import io
import pandas as pd
from sqlalchemy import text
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, Response
from config import Config
from database.db import engine, get_db_session
from database.schema import init_db, DimTime, DimProduct, DimCustomer, DimRegion, FactSales
from modules.ingestion import save_uploaded_file, load_dataset
from modules.profiling import generate_profile
from modules.etl import execute_etl
from modules.warehouse import load_warehouse_from_df, get_warehouse_stats, query_warehouse_table
from modules.olap import execute_olap_rollup, execute_olap_drilldown, execute_olap_slice, execute_olap_dice, execute_olap_pivot
from modules.clustering import run_kmeans_clustering
from modules.classification import train_classification_models
from modules.association_rules import run_apriori_mining
from modules.mining import auto_detect_mining_tasks
from modules.reporting import generate_pdf_summary_report, export_query_to_csv

app = Flask(__name__)
app.config.from_object(Config)

# Ensure required workspace folders exist
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.PROCESSED_FOLDER, exist_ok=True)
os.makedirs(Config.SAMPLE_DATA_FOLDER, exist_ok=True)

# Application state in memory for active dataset
active_state = {
    'raw_df': None,
    'raw_filepath': None,
    'profile': None,
    'cleaned_df': None,
    'etl_result': None,
    'cluster_result': None,
    'classification_result': None,
    'apriori_result': None
}

# Initialize Database tables
with app.app_context():
    init_db()

def get_current_df():
    """Returns cleaned DataFrame if available, otherwise raw DataFrame, or fallback to sample."""
    if active_state['cleaned_df'] is not None:
        return active_state['cleaned_df']
    if active_state['raw_df'] is not None:
        return active_state['raw_df']
    
    # Auto-load demo sample if nothing uploaded yet
    sample_csv = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
    if os.path.exists(sample_csv):
        df = pd.read_csv(sample_csv)
        active_state['raw_df'] = df
        active_state['raw_filepath'] = sample_csv
        active_state['profile'] = generate_profile(df)
        return df
    return None

# ==========================================
# 1. HOME & OVERVIEW
# ==========================================
@app.route('/')
def index():
    return render_template('index.html')

# ==========================================
# 2. DATA INGESTION & UPLOAD
# ==========================================
@app.route('/upload', methods=['GET'])
def upload_page():
    return render_template('upload.html')

@app.route('/upload/file', methods=['POST'])
def upload_file_route():
    file = request.files.get('dataset_file')
    filepath, filename, err = save_uploaded_file(file)
    if err:
        flash(err, 'error')
        return redirect(url_for('upload_page'))
    
    try:
        df = load_dataset(filepath)
        active_state['raw_df'] = df
        active_state['raw_filepath'] = filepath
        active_state['cleaned_df'] = None
        active_state['profile'] = generate_profile(df)
        flash(f"Successfully uploaded and parsed '{filename}' ({len(df):,} records, {len(df.columns)} columns).", 'success')
        return redirect(url_for('profiling_page'))
    except Exception as e:
        flash(f"Failed to parse uploaded dataset: {str(e)}", 'error')
        return redirect(url_for('upload_page'))

@app.route('/upload/sample', methods=['POST'])
def load_sample_data_route():
    sample_csv = os.path.join(Config.SAMPLE_DATA_FOLDER, 'retail_sales.csv')
    if not os.path.exists(sample_csv):
        # Generate on the fly
        from sample_data.generate_samples import generate_retail_dataset
        generate_retail_dataset(sample_csv, 5200)
        
    df = pd.read_csv(sample_csv)
    active_state['raw_df'] = df
    active_state['raw_filepath'] = sample_csv
    active_state['cleaned_df'] = None
    active_state['profile'] = generate_profile(df)
    
    # Automatically execute ETL & load warehouse for instantaneous exploration
    etl_res = execute_etl(df, missing_strategy='mean', remove_dups=True)
    active_state['cleaned_df'] = pd.read_csv(etl_res['saved_path'])
    active_state['etl_result'] = etl_res
    load_warehouse_from_df(active_state['cleaned_df'])

    flash("Pre-packaged retail sales dataset (5,200 records) successfully loaded into Warehouse!", "success")
    return redirect(url_for('profiling_page'))

@app.route('/sample/download/<filename>')
def download_sample_file(filename):
    """Allows users to download realistic sample datasets to their computer to upload them."""
    allowed = {
        'electronics_sales_upload.csv',
        'superstore_sales_sample.csv',
        'healthcare_hospital_admissions.csv',
        'ecommerce_orders_sample.xlsx'
    }
    if filename not in allowed:
        flash("Invalid sample dataset requested.", "error")
        return redirect(url_for('upload_page'))
    
    file_path = os.path.join(Config.SAMPLE_DATA_FOLDER, filename)
    if not os.path.exists(file_path):
        flash("Sample file not found on server.", "error")
        return redirect(url_for('upload_page'))
        
    return send_file(file_path, as_attachment=True, download_name=filename)

# ==========================================
# 3. DATA PROFILING
# ==========================================
@app.route('/profiling')
def profiling_page():
    df = get_current_df()
    if active_state['profile'] is None and df is not None:
        active_state['profile'] = generate_profile(df)
    return render_template('profiling.html', profile=active_state['profile'])

# ==========================================
# 4. DATA CLEANING & ETL
# ==========================================
@app.route('/etl', methods=['GET'])
def etl_page():
    df = get_current_df()
    columns = list(df.columns) if df is not None else []
    num_cols = df.select_dtypes(include=['number']).columns.tolist() if df is not None else []
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist() if df is not None else []
    return render_template(
        'etl.html',
        etl_result=active_state.get('etl_result'),
        columns=columns,
        num_cols=num_cols,
        cat_cols=cat_cols
    )

@app.route('/etl/run', methods=['POST'])
def run_etl_route():
    df = active_state['raw_df']
    if df is None:
        df = get_current_df()
    if df is None:
        flash("Please upload a dataset first.", "warning")
        return redirect(url_for('upload_page'))

    strategy = request.form.get('missing_strategy', 'mean')
    remove_dups = 'remove_dups' in request.form
    encode_cats = 'encode_cats' in request.form
    scale_numerics = 'scale_numerics' in request.form
    load_warehouse = 'load_warehouse' in request.form

    # Optional user custom mappings
    custom_mappings = {
        'order_date': request.form.get('map_order_date'),
        'category': request.form.get('map_category'),
        'subcategory': request.form.get('map_subcategory'),
        'product_name': request.form.get('map_product_name'),
        'region': request.form.get('map_region'),
        'quantity': request.form.get('map_quantity'),
        'sales': request.form.get('map_sales'),
        'profit': request.form.get('map_profit')
    }

    try:
        etl_result = execute_etl(
            df,
            missing_strategy=strategy,
            remove_dups=remove_dups,
            encode_cats=encode_cats,
            scale_numerics=scale_numerics
        )
        active_state['etl_result'] = etl_result
        active_state['cleaned_df'] = pd.read_csv(etl_result['saved_path'])

        if load_warehouse:
            w_audit = load_warehouse_from_df(active_state['cleaned_df'], custom_mappings=custom_mappings)
            etl_result['warehouse_mapping'] = w_audit.get('column_mapping_used', {})
            etl_result['domain_schema'] = w_audit.get('domain_schema', {})
            active_state['warehouse_domain_schema'] = w_audit.get('domain_schema', {})
            flash("ETL transformation complete & data successfully populated into Star-Schema Warehouse!", "success")
        else:
            flash("ETL transformation pipeline executed successfully.", "success")
        return redirect(url_for('etl_page'))
    except Exception as e:
        flash(f"ETL Execution failed: {str(e)}", "error")
        return redirect(url_for('etl_page'))

@app.route('/download/cleaned')
def download_cleaned_dataset():
    if active_state['etl_result'] and os.path.exists(active_state['etl_result']['saved_path']):
        return send_file(active_state['etl_result']['saved_path'], as_attachment=True, download_name="cleaned_dataset.csv")
    cleaned_file = os.path.join(Config.PROCESSED_FOLDER, 'cleaned_dataset.csv')
    if os.path.exists(cleaned_file):
        return send_file(cleaned_file, as_attachment=True, download_name="cleaned_dataset.csv")
    flash("No cleaned dataset available for download.", "warning")
    return redirect(url_for('etl_page'))

# ==========================================
# 5. DATA WAREHOUSE & STAR SCHEMA
# ==========================================
@app.route('/warehouse')
def warehouse_page():
    selected_table = request.args.get('table', 'fact_sales')
    stats = get_warehouse_stats()
    table_data = query_warehouse_table(selected_table, limit=50)
    
    # Pass metadata about which dataset is loaded in warehouse
    etl_res = active_state.get('etl_result') or {}
    mapping = etl_res.get('warehouse_mapping') or {}
    domain_schema = active_state.get('warehouse_domain_schema') or etl_res.get('domain_schema')
    
    # If domain_schema not set yet, infer from cleaned_df or raw_df if available
    if not domain_schema:
        active_df = active_state.get('cleaned_df')
        if active_df is None and active_state.get('raw_filepath') and os.path.exists(active_state['raw_filepath']):
            try:
                active_df = pd.read_csv(active_state['raw_filepath'])
            except Exception:
                pass
        if active_df is not None:
            cols_lower = [str(c).lower() for c in active_df.columns]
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
    
    if not domain_schema:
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

    dataset_name = active_state.get('raw_filepath', 'Dataset')
    if dataset_name:
        dataset_name = os.path.basename(dataset_name)
        
    return render_template(
        'warehouse.html',
        stats=stats,
        table_data=table_data,
        selected_table=selected_table,
        mapping=mapping,
        domain_schema=domain_schema,
        dataset_name=dataset_name
    )

# ==========================================
# 6. OLAP OPERATIONS EXPLORER
# ==========================================
@app.route('/olap')
def olap_page():
    # 1. Rollup
    rollup_level = request.args.get('level', 'month')
    rollup_data = execute_olap_rollup(level=rollup_level)

    # 2. Drilldown
    dd_year = request.args.get('dd_year')
    dd_quarter = request.args.get('dd_quarter')
    dd_month = request.args.get('dd_month')
    drilldown_data = execute_olap_drilldown(year=dd_year, quarter=dd_quarter, month=dd_month)

    # 3. Slice
    slice_dim = request.args.get('slice_dim', 'category')
    slice_data = execute_olap_slice(dimension=slice_dim)

    # 4. Dice
    dice_filters = {
        'category': request.args.get('dice_cat'),
        'region': request.args.get('dice_reg'),
        'segment': request.args.get('dice_seg')
    }
    dice_data = execute_olap_dice(filters=dice_filters)

    # 5. Pivot
    p_row = request.args.get('p_row', 'category')
    p_col = request.args.get('p_col', 'region')
    p_measure = request.args.get('p_measure', 'sales_amount')
    pivot_data = execute_olap_pivot(row_dim=p_row, col_dim=p_col, measure=p_measure)

    return render_template(
        'olap.html',
        rollup_level=rollup_level,
        rollup_data=rollup_data,
        drilldown_data=drilldown_data,
        slice_dim=slice_dim,
        slice_data=slice_data,
        dice_data=dice_data,
        p_row=p_row,
        p_col=p_col,
        p_measure=p_measure,
        pivot_data=pivot_data
    )

# ==========================================
# 7. DATA MINING ENGINE WORKBENCH
# ==========================================
@app.route('/mining')
def mining_page():
    return render_template('mining.html')

@app.route('/mining/clustering', methods=['GET'])
def clustering_page():
    df = get_current_df()
    if df is None:
        flash("Please upload a dataset first.", "warning")
        return redirect(url_for('upload_page'))
    
    recommendations = auto_detect_mining_tasks(df)
    numeric_features = recommendations['clustering_features']
    
    return render_template(
        'clustering.html',
        numeric_features=numeric_features,
        cluster_result=active_state.get('cluster_result'),
        selected_features=active_state.get('cluster_features', []),
        n_clusters=active_state.get('cluster_k', 3)
    )

@app.route('/mining/clustering/run', methods=['POST'])
def run_clustering_route():
    df = get_current_df()
    n_clusters = int(request.form.get('n_clusters', 3))
    features = request.form.getlist('features')
    
    try:
        res = run_kmeans_clustering(df, feature_cols=features, n_clusters=n_clusters)
        active_state['cluster_result'] = res
        active_state['cluster_features'] = features
        active_state['cluster_k'] = n_clusters
        flash(f"K-Means clustering completed with k={n_clusters} (Silhouette: {res['silhouette_score']})", "success")
    except Exception as e:
        flash(f"Clustering error: {str(e)}", "error")
        
    return redirect(url_for('clustering_page'))

@app.route('/mining/classification', methods=['GET'])
def classification_page():
    df = get_current_df()
    if df is None:
        flash("Please upload a dataset first.", "warning")
        return redirect(url_for('upload_page'))
    
    recommendations = auto_detect_mining_tasks(df)
    candidate_targets = recommendations['classification_targets']
    
    return render_template(
        'classification.html',
        candidate_targets=candidate_targets,
        class_result=active_state.get('classification_result'),
        selected_target=active_state.get('classification_target')
    )

@app.route('/mining/classification/run', methods=['POST'])
def run_classification_route():
    df = get_current_df()
    target_col = request.form.get('target_col')
    test_size = float(request.form.get('test_size', 0.25))

    try:
        res = train_classification_models(df, target_col=target_col, test_size=test_size)
        active_state['classification_result'] = res
        active_state['classification_target'] = target_col
        flash(f"Trained Decision Tree (Acc: {res['decision_tree']['accuracy']*100:.1f}%) and Random Forest (Acc: {res['random_forest']['accuracy']*100:.1f}%)", "success")
    except Exception as e:
        flash(f"Classification error: {str(e)}", "error")
        
    return redirect(url_for('classification_page'))

@app.route('/mining/association', methods=['GET'])
def association_page():
    return render_template(
        'association.html',
        apriori_result=active_state.get('apriori_result'),
        min_support=active_state.get('apriori_min_support', 0.01),
        min_confidence=active_state.get('apriori_min_conf', 0.1),
        min_lift=active_state.get('apriori_min_lift', 1.0)
    )

@app.route('/mining/association/run', methods=['POST'])
def run_association_route():
    df = get_current_df()
    min_sup = float(request.form.get('min_support', 0.01))
    min_conf = float(request.form.get('min_confidence', 0.1))
    min_lift = float(request.form.get('min_lift', 1.0))

    try:
        res = run_apriori_mining(df, min_support=min_sup, min_confidence=min_conf, min_lift=min_lift)
        active_state['apriori_result'] = res
        active_state['apriori_min_support'] = min_sup
        active_state['apriori_min_conf'] = min_conf
        active_state['apriori_min_lift'] = min_lift
        flash(f"Extracted {res['total_rules']} association rules across {res['transaction_count']} transactions.", "success")
    except Exception as e:
        flash(f"Apriori mining error: {str(e)}", "error")

    return redirect(url_for('association_page'))

# ==========================================
# 8. ANALYTICS DASHBOARD
# ==========================================
@app.route('/dashboard')
def dashboard_page():
    # Dynamic Filters
    f_cat = request.args.get('f_cat')
    f_reg = request.args.get('f_reg')
    f_yr = request.args.get('f_yr')

    with engine.connect() as conn:
        # Get filter options
        categories = pd.read_sql("SELECT DISTINCT category FROM dim_product ORDER BY category", conn)['category'].tolist()
        regions = pd.read_sql("SELECT DISTINCT region_name FROM dim_region ORDER BY region_name", conn)['region_name'].tolist()
        years = pd.read_sql("SELECT DISTINCT year FROM dim_time ORDER BY year", conn)['year'].tolist()

        # Build dynamic where clause for SQL queries
        where_clauses = []
        params = {}
        if f_cat:
            where_clauses.append("dp.category = :cat")
            params['cat'] = f_cat
        if f_reg:
            where_clauses.append("dr.region_name = :reg")
            params['reg'] = f_reg
        if f_yr:
            where_clauses.append("dt.year = :yr")
            params['yr'] = int(f_yr)

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        # KPI Queries
        kpi_sql = f"""
        SELECT 
            COUNT(f.sales_id) as total_orders,
            COUNT(DISTINCT f.customer_id) as total_customers,
            ROUND(COALESCE(SUM(f.sales_amount), 0), 2) as total_sales,
            ROUND(COALESCE(SUM(f.profit), 0), 2) as total_profit,
            ROUND(COALESCE(AVG(f.sales_amount), 0), 2) as avg_order_value
        FROM fact_sales f
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        """
        kpis_df = pd.read_sql(text(kpi_sql), conn, params=params)
        kpis = kpis_df.iloc[0].to_dict() if not kpis_df.empty else {}

        # 1. Sales by Category
        cat_sql = f"""
        SELECT dp.category, ROUND(SUM(f.sales_amount), 2) as sales
        FROM fact_sales f
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        GROUP BY dp.category
        ORDER BY sales DESC
        """
        cat_sales = pd.read_sql(text(cat_sql), conn, params=params).to_dict(orient='records')

        # 2. Monthly Trend
        trend_sql = f"""
        SELECT (dt.year || '-' || printf('%02d', dt.month)) as period, ROUND(SUM(f.sales_amount), 2) as sales, ROUND(SUM(f.profit), 2) as profit
        FROM fact_sales f
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        GROUP BY dt.year, dt.month
        ORDER BY dt.year, dt.month
        """
        monthly_trend = pd.read_sql(text(trend_sql), conn, params=params).to_dict(orient='records')

        # 3. Profit by Region
        reg_sql = f"""
        SELECT dr.region_name as region, ROUND(SUM(f.profit), 2) as profit
        FROM fact_sales f
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        GROUP BY dr.region_name
        ORDER BY profit DESC
        """
        region_profit = pd.read_sql(text(reg_sql), conn, params=params).to_dict(orient='records')

        # 4. Customer Segment share
        seg_sql = f"""
        SELECT dc.segment, ROUND(SUM(f.sales_amount), 2) as sales
        FROM fact_sales f
        JOIN dim_customer dc ON f.customer_id = dc.customer_id
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        GROUP BY dc.segment
        ORDER BY sales DESC
        """
        segment_share = pd.read_sql(text(seg_sql), conn, params=params).to_dict(orient='records')

        # Top 10 Products
        top_sql = f"""
        SELECT dp.product_name, dp.category, dp.subcategory, SUM(f.quantity) as units_sold, ROUND(SUM(f.sales_amount), 2) as revenue, ROUND(SUM(f.profit), 2) as profit
        FROM fact_sales f
        JOIN dim_product dp ON f.product_id = dp.product_id
        JOIN dim_region dr ON f.region_id = dr.region_id
        JOIN dim_time dt ON f.time_id = dt.time_id
        {where_sql}
        GROUP BY dp.product_name, dp.category, dp.subcategory
        ORDER BY revenue DESC
        LIMIT 10
        """
        top_products = pd.read_sql(text(top_sql), conn, params=params).to_dict(orient='records')

    charts = {
        'category_sales': cat_sales,
        'monthly_trend': monthly_trend,
        'region_profit': region_profit,
        'segment_share': segment_share
    }

    return render_template(
        'dashboard.html',
        kpis=kpis,
        charts=charts,
        top_products=top_products,
        categories=categories,
        regions=regions,
        years=years,
        selected_cat=f_cat,
        selected_reg=f_reg,
        selected_yr=f_yr
    )

# ==========================================
# 9. REPORTS & EXPORTS
# ==========================================
@app.route('/reports')
def reports_page():
    return render_template('reports.html')

@app.route('/export/warehouse/csv')
def export_warehouse_csv():
    query = """
    SELECT 
        f.sales_id, dt.date, dt.year, dt.quarter, dt.month,
        dp.product_name, dp.category, dp.subcategory,
        dc.customer_name, dc.segment,
        dr.region_name, dr.state,
        f.quantity, f.sales_amount, f.profit
    FROM fact_sales f
    JOIN dim_time dt ON f.time_id = dt.time_id
    JOIN dim_product dp ON f.product_id = dp.product_id
    JOIN dim_customer dc ON f.customer_id = dc.customer_id
    JOIN dim_region dr ON f.region_id = dr.region_id
    ORDER BY f.sales_id ASC
    """
    csv_data = export_query_to_csv(query)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=warehouse_fact_sales_export.csv"}
    )

@app.route('/export/pdf')
def download_pdf_report_route():
    stats = get_warehouse_stats()
    olap_summary = execute_olap_rollup(level='month')
    
    # Extract mining stats if available
    dt_acc = "N/A"
    rf_acc = "N/A"
    if active_state.get('classification_result'):
        dt_acc = f"{active_state['classification_result']['decision_tree']['accuracy']*100:.1f}%"
        rf_acc = f"{active_state['classification_result']['random_forest']['accuracy']*100:.1f}%"

    km_k = active_state.get('cluster_k', 3)
    sil = "N/A"
    if active_state.get('cluster_result') and active_state['cluster_result'].get('silhouette_score') is not None:
        sil = str(active_state['cluster_result']['silhouette_score'])

    total_rules = 0
    if active_state.get('apriori_result'):
        total_rules = active_state['apriori_result'].get('total_rules', 0)

    mining_summary = {
        'dt_accuracy': dt_acc,
        'rf_accuracy': rf_acc,
        'kmeans_k': km_k,
        'silhouette_score': sil,
        'total_rules': total_rules
    }

    pdf_bytes = generate_pdf_summary_report(stats, olap_summary, mining_summary)
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-disposition": "attachment; filename=capstone_dwdm_analytical_report.pdf"}
    )

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    app.run(host='0.0.0.0', port=port, debug=True, use_reloader=False)
