# Final Year Capstone Project Demonstration Guide

**Project Title:** Design and Development of an Automated Data Mining and Data Warehousing Platform for Intelligent Dataset Analysis and OLAP Operations  
**Framework:** Flask (Python 3.13) | SQLAlchemy | SQLite | Scikit-learn | Mlxtend | Bootstrap 5 | Plotly.js

---

## 1. Quick Start Commands

To run the application locally on your machine:

```powershell
# Step 1: Open Terminal and navigate to the project directory
cd d:\Myfiles\Downloads\dwdm\automated_data_platform

# Step 2: Install required Python dependencies
pip install -r requirements.txt

# Step 3: Run the full automated verification test suite
python -m unittest discover -s tests

# Step 4: Start the Flask web application
python app.py
```

Open your browser and navigate to:
👉 **`http://localhost:5000`**

---

## 2. Step-by-Step Evaluator Demonstration Script

Follow these exact steps during your final evaluation presentation:

### Step 1: Platform Overview (`/`)
- **Action:** Open `http://localhost:5000/`.
- **Explanation:** Explain that this platform is a unified end-to-end system that connects raw data ingestion, profiling, cleaning, star-schema data warehousing, multidimensional OLAP queries, data mining, and interactive visualization.
- **Expected Output:** You will see the complete 5-stage architecture pipeline banner with links to each module.

### Step 2: Data Ingestion (`/upload`)
- **Action:** Click **"Dataset Upload"** in the sidebar. Click the green button: **"Load Pre-packaged 5,200 Retail Dataset"** (or upload your own custom `.csv` or `.xlsx` file).
- **Explanation:** The system validates the file format, checks file limits (up to 32MB), reads rows using Pandas, and triggers automated profiling.
- **Expected Output:** Success banner: *"Pre-packaged retail sales dataset (5,200 records) successfully loaded into Warehouse!"* and automatic redirect to Data Profiling.

### Step 3: Automated Data Profiling (`/profiling`)
- **Action:** Review the structural inspection metrics cards.
- **Explanation:** 
  - Total Records: **5,200**
  - Total Columns: **14**
  - Duplicate Rows: **0**
  - Data Types Identified: **3 Numerical | 10 Categorical | 1 DateTime**
- **Expected Output:** A comprehensive column schema table displaying missing counts, missing percentage, unique values, Min/Mean/Max for numerical features, and Mode for categorical columns.

### Step 4: Cleaning & ETL Pipeline (`/etl`)
- **Action:** Click **"Data Cleaning & ETL"** in the sidebar.
  - Choose a Missing Value Strategy (e.g. *Mean Imputation*).
  - Ensure *Remove Duplicate Records*, *Categorical Label Encoding*, and *Auto-load processed data into Star-Schema Warehouse* are checked.
  - Click **"Execute ETL Transformation"**.
- **Explanation:** Demonstrates actual data engineering operations—imputing missing values, stripping duplicates, computing StandardScaler z-scores, and populating relational tables.
- **Expected Output:** Cleaned record count (5,200), a detailed step-by-step Transformation Audit Log, and an active **"Download Cleaned CSV"** button.

### Step 5: Star-Schema Data Warehouse (`/warehouse`)
- **Action:** Navigate to **"Data Warehouse"**.
- **Explanation:** Point out the Star-Schema relational model:
  - Central **`Fact_Sales`** (5,200 transactions)
  - **`Dim_Time`** (1,093 calendar date dimensions)
  - **`Dim_Product`** (60 catalog products)
  - **`Dim_Customer`** (300 enterprise customers)
  - **`Dim_Region`** (25 states across 5 regions)
- **Expected Output:** KPI summary showing Total Revenue in INR (₹14,561,846.90). Use the table dropdown to browse rows from each dimension or fact table.

### Step 6: OLAP Multidimensional Explorer (`/olap`)
Demonstrate all 5 standard OLAP operations:
1. **Roll-up:** Click the **"Roll-up"** tab. Select *Yearly Roll-up* or *Quarterly Roll-up* to show aggregation from daily sales up the time hierarchy.
2. **Drill-down:** Click the **"Drill-down"** tab. Select Year: `2024`, Quarter: `Q1` to navigate from yearly totals down to individual months.
3. **Slice:** Click the **"Slice"** tab. Select *Slice by Category* or *Slice by Region* to demonstrate single-dimension sub-setting.
4. **Dice:** Click the **"Dice"** tab. Select Category: `Technology`, Region: `West`, Customer Segment: `Corporate` to show multi-dimensional cube filtering.
5. **Pivot:** Click the **"Pivot"** tab. Select Row: `Category`, Col: `Region`, Measure: `Sales (₹)`. Click **"Pivot"** to display the dynamic cross-tabulation matrix.

### Step 7: Automated Data Mining Workbench (`/mining`)
Demonstrate the three machine learning engines:
1. **K-Means Clustering (`/mining/clustering`):**
   - Select $k=3$ and numerical features (`Sales`, `Profit`, `Quantity`). Click **"Execute Clustering"**.
   - **Expected Output:** **Elbow Method Curve** (inertias for $k=2..8$), **Silhouette Score (0.407)**, cluster centroid profiles, and an interactive Plotly 2D scatter plot.
2. **Predictive Classification (`/mining/classification`):**
   - Select target column: `Category` and test split: `25%`. Click **"Train & Evaluate Models"**.
   - **Expected Output:** Head-to-head comparison table between **Decision Tree (Accuracy: 81.0%)** and **Random Forest (Accuracy: 87.1%)**, feature importance, and full Confusion Matrix.
3. **Association Rule Mining (`/mining/association`):**
   - Set Min Support: `0.05`, Min Confidence: `0.1`, Min Lift: `0.8`. Click **"Mine Association Rules"**.
   - **Expected Output:** 50 discovered market basket affinity rules displaying Antecedent, Consequent, Support, Confidence, and Lift.

### Step 8: Interactive Analytics Dashboard (`/dashboard`)
- **Action:** Open `http://localhost:5000/dashboard`.
- **Explanation:** 
  - Live KPI cards: Total Sales (₹14,561,846.90), Net Profit (₹3,639,598.67), Total Orders (5,200), Total Customers (300), Average Order Value (₹2,800.36).
  - Interactive Plotly visualizations: Sales by Category, Monthly Sales Trajectory, Profit by Territory, Customer Segment share, and Top 10 Best-Selling Products.
  - Filter by Category or Region to show real-time dynamic dashboard updates.

### Step 9: Reports & Downloads (`/reports`)
- **Action:** Open `http://localhost:5000/reports`.
- **Explanation:**
  - Click **"Download Capstone PDF Report"** to compile and download a formal, publication-ready PDF analytical summary report.
  - Click **"Fact_Sales Warehouse Table (CSV)"** to download the complete 5,200 transaction relational table in CSV format.

---

## 3. Pre-captured Application Screenshots

High-resolution screenshots for each page are pre-captured and stored in [`static/screenshots`](file:///d:/Myfiles/Downloads/dwdm/automated_data_platform/static/screenshots):

- `01_overview.png`: Home Overview & System Architecture
- `02_upload.png`: Dataset Ingestion & Validation
- `03_profiling.png`: Dataset Profiling & Distribution
- `04_etl.png`: ETL Transformation Pipeline & Audit Log
- `05_warehouse.png`: Star Schema Model & Database Browser
- `06_olap_rollup.png`: OLAP Operation 1 - Roll-up
- `07_olap_drilldown.png`: OLAP Operation 2 - Drill-down
- `08_olap_slice.png`: OLAP Operation 3 - Slice
- `09_olap_dice.png`: OLAP Operation 4 - Dice
- `10_olap_pivot.png`: OLAP Operation 5 - Pivot Cross-tab Matrix
- `11_mining_workbench.png`: Data Mining Hub
- `12_clustering_results.png`: K-Means Clustering & Elbow Method
- `13_classification_results.png`: Decision Tree vs Random Forest
- `14_association_rules.png`: Apriori Market Basket Affinity Rules
- `15_analytics_dashboard.png`: Interactive Analytics Dashboard (INR ₹)
- `16_reports_and_downloads.png`: PDF Report & CSV Data Export
