# Automated Data Mining & Data Warehousing Platform

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/Academic-Capstone%20Project-orange.svg)]()

> **Final-Year Academic Capstone Project**  
> **Project Title:** Design and Development of an Automated Data Mining and Data Warehousing Platform for Intelligent Dataset Analysis and OLAP Operations.

---

## 1. Project Overview

This platform provides an integrated web-based system that allows users to ingest raw CSV and Excel datasets, automatically generate comprehensive data profiling reports, execute customizable ETL cleaning pipelines, transform and load data into a relational **Star-Schema Data Warehouse**, perform multidimensional **OLAP operations**, execute automated **Machine Learning Data Mining algorithms**, and visualize insights on an interactive **Plotly.js Dashboard** with publication-ready CSV and PDF reporting.

---

## 2. System Architecture

```text
Dataset Upload (CSV / Excel)
        │
        ▼
Data Validation (Format & Size Checking)
        │
        ▼
Automated Data Profiling (Schema, Distribution & Missing Value Detection)
        │
        ▼
Data Cleaning & ETL (Imputation, Duplicate Removal, Encoding, Scaling)
        │
        ▼
Star-Schema Data Warehouse (Fact_Sales, Dim_Time, Dim_Product, Dim_Customer, Dim_Region)
        │
        ├─────────────────────────────────────┬────────────────────────────────────┐
        ▼                                     ▼                                    ▼
Automated Data Mining Engines           OLAP Operations Engine             Interactive Dashboard
  • K-Means (Elbow & Silhouette)          • Roll-up (Month/Year)             • 5 Core KPIs (AOV, Sales, Profit)
  • Decision Tree Classification          • Drill-down (Granular)            • Interactive Plotly.js Visuals
  • Random Forest (Ensemble)              • Slice (Single Dimension)         • Dynamic Dimension Filtering
  • Apriori Association Rules             • Dice (Multi-Dimension)           • CSV & PDF Report Exports
                                          • Pivot (Cross-Tab Matrix)
```

---

## 3. Technology Stack

- **Backend:** Python 3.13+, Flask, SQLAlchemy, Pandas, NumPy
- **Machine Learning & Mining:** Scikit-learn (K-Means, DecisionTreeClassifier, RandomForestClassifier), Mlxtend (Apriori, Association Rules)
- **Database:** SQLite Star-Schema Data Warehouse with foreign-key relationships
- **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, FontAwesome, Plotly.js
- **Reporting:** ReportLab (PDF Engine), RFC-4180 CSV Export

---

## 4. Star-Schema Data Warehouse Architecture

### Fact Table
- **`Fact_Sales`**: `sales_id` (PK), `time_id` (FK), `product_id` (FK), `customer_id` (FK), `region_id` (FK), `quantity`, `sales_amount`, `profit`.

### Dimension Tables
- **`Dim_Time`**: `time_id` (PK), `date`, `day`, `month`, `quarter`, `year`.
- **`Dim_Product`**: `product_id` (PK), `product_name`, `category`, `subcategory`.
- **`Dim_Customer`**: `customer_id` (PK), `customer_name`, `segment`.
- **`Dim_Region`**: `region_id` (PK), `region_name`, `state`, `country`.

---

## 5. Module Details

### Module 1: Ingestion, Profiling & ETL
- File validation (CSV, XLSX, XLS, up to 32MB).
- Profiling: total rows, columns, duplicate rows, missing percentage, unique values, statistical five-number summary.
- ETL: Missing value strategies (Mean, Median, Zero, Drop), duplicate pruning, categorical Label Encoding, and StandardScaler/MinMaxScaler.
- Cleaned dataset download.

### Module 2: Data Mining Engine
- **K-Means Clustering:** Automatic Elbow Method analysis ($k=2..8$), Silhouette Score computation, 2D scatter projection, and cluster centroid profiling.
- **Predictive Classification:** Decision Tree vs. Random Forest head-to-head comparison with real test-split evaluation (Accuracy, Weighted Precision, Recall, F1-Score, and Confusion Matrix).
- **Association Rule Mining:** Apriori algorithm with transaction matrix conversion, frequent itemset generation, and confidence/support/lift rule discovery.

### Module 3: OLAP Multidimensional Analysis
1. **Roll-up:** Granular daily sales to quarterly and yearly aggregates.
2. **Drill-down:** High-level yearly sales to quarterly, monthly, and daily breakdowns.
3. **Slice:** Filter across a single dimension (e.g. Category or Territory).
4. **Dice:** Multi-dimensional subcube filtering across Category, Region, and Customer Segment.
5. **Pivot:** Cross-tabulation rotation of dimensional axes (e.g. Category $\times$ Region with Sales/Profit/Quantity measures).

### Module 4: Interactive Dashboard & Reporting
- 5 Executive KPI cards: Total Sales, Total Profit, Total Orders, Total Customers, and Average Order Value (AOV).
- Interactive Plotly visualizations: Category sales, Monthly revenue trajectories, Territorial profit, and Customer segments.
- Publication-ready PDF generation with ReportLab and CSV exports.

---

## 6. Installation & Execution Guide

### Prerequisites
- Python 3.10+ installed
- `pip` package manager

### Step 1: Navigate to the project directory
```bash
cd automated_data_platform
```

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run automated unit tests
```bash
python -m unittest discover -s tests
```

### Step 4: Launch the web application
```bash
python app.py
```
Open your browser and navigate to:
**`http://localhost:5050`**

---

## 7. Automated Test Suite

The application includes automated unit tests covering all system modules:
- `tests/test_ingestion.py`: Verifies CSV/Excel file validation and parsing.
- `tests/test_etl.py`: Verifies profiling statistics, duplicate removal, and missing imputation.
- `tests/test_warehouse.py`: Validates star-schema tables, primary/foreign key loading, and aggregations.
- `tests/test_olap.py`: Tests Roll-up, Drill-down, Slice, Dice, and Pivot query outputs.
- `tests/test_mining.py`: Tests K-Means clustering, Decision Tree, Random Forest, and Apriori rule mining.
