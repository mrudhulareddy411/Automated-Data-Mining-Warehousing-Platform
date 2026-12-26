# Automated Data Mining & Data Warehousing Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/Academic-Capstone%20Project-orange.svg)]()

> **Project Title:** Design and Development of an Automated Data Mining and Data Warehousing Platform for Intelligent Dataset Analysis and OLAP Operations.

---

## Overview

An end-to-end web-based **Data Mining, ETL, Star-Schema Data Warehousing, OLAP, and Analytics Dashboard** platform built with **Flask, Pandas, NumPy, Scikit-learn, Mlxtend, SQLAlchemy (SQLite), Bootstrap 5, Plotly.js, and ReportLab**.

Users can upload CSV or Excel datasets, profile data quality, execute configurable ETL pipelines, load records into a Star-Schema data warehouse (plus preserve the full native cleaned dataset table `warehouse_dataset_raw`), explore all five OLAP operations, run automated Machine Learning models, and export CSV and PDF reports.

---

## System Architecture

```text
Dataset Upload (CSV / Excel)
        │
        ▼
Data Validation (Format & Size Limits)
        │
        ▼
Automated Data Profiling (Types, Missing Values, Duplicates, Stats)
        │
        ▼
Data Cleaning & ETL (Imputation, Deduplication, Encoding, Scaling)
        │
        ▼
Data Warehouse (SQLite Star Schema + warehouse_dataset_raw)
        │
        ├─────────────────────────────────┬──────────────────────────────────┐
        ▼                                 ▼                                  ▼
Automated Data Mining               OLAP Operations Engine             Analytics & Reporting
  • K-Means (Elbow & Silhouette)      • Roll-up (Month/Quarter/Year)     • Dynamic KPIs & Filters
  • Decision Tree Classification      • Drill-down (Granular Time)       • Interactive Plotly.js Charts
  • Random Forest Comparison          • Slice (Single Dimension)         • RFC-4180 CSV Export
  • Apriori Association Rules         • Dice (Multi-Dimension Filter)    • ReportLab PDF Report
                                      • Pivot (Cross-Tab Matrix)
```

---

## Key Features

### 1. Data Ingestion, Profiling & ETL
- Upload `.csv`, `.xlsx`, and `.xls` files (up to 32 MB) or load built-in sample datasets.
- Inspect row/column counts, inferred types (numerical, categorical, datetime), missing values, duplicate counts, unique values, and summary statistics.
- Clean datasets using configurable missing-value strategies (`mean_mode`, `median`, `zero`, `drop`), duplicate removal, categorical encoding, and numeric scaling, with CSV download of cleaned output.

### 2. Star-Schema Data Warehouse
- Relational SQLite schema managed via SQLAlchemy:
  - **Fact Table:** `fact_sales` (`sales_id`, `time_id`, `product_id`, `customer_id`, `region_id`, `quantity`, `sales_amount`, `profit`)
  - **Dimension Tables:** `dim_time`, `dim_product`, `dim_customer`, `dim_region`
- Also stores `warehouse_dataset_raw` in SQLite to retain all original columns of any uploaded dataset (such as healthcare, banking, text classification, or retail schemas) alongside dynamic Star-Schema label mapping.

### 3. OLAP Operations Explorer
- **Roll-up:** Aggregate metrics across `year`, `quarter`, and `month`.
- **Drill-down:** Navigate down from yearly/quarterly/monthly summaries to daily transactions.
- **Slice:** Analyze performance along one chosen dimension (`category`, `region`, `segment`).
- **Dice:** Filter the warehouse subcube across multiple dimensions simultaneously.
- **Pivot:** Rotate rows and columns dynamically across chosen dimensions and measures.

### 4. Automated Data Mining Engine
- **K-Means Clustering:** Feature scaling, Elbow Method evaluation (`k=2..8`), Silhouette Score, 2D projection, and cluster profiles.
- **Classification:** Train/test comparison of **Decision Tree** vs. **Random Forest** (Accuracy, Precision, Recall, F1-Score, Confusion Matrix).
- **Association Rule Mining:** **Apriori** frequent itemsets and association rules ranked by Support, Confidence, and Lift.

### 5. Interactive Dashboard & Exports
- Database-backed KPI cards (Total Sales, Total Profit, Total Orders, Total Customers, Average Order Value) with `₹` currency formatting and dynamic Category, Region, and Year filters.
- Interactive Plotly.js charts, full warehouse CSV export, and ReportLab PDF analytical summary export.

---

## Project Structure

```text
Automated-Data-Mining-Warehousing-Platform/
├── .gitignore
├── README.md
└── automated_data_platform/
    ├── app.py                        # Flask application & routes
    ├── config.py                     # App, upload, and SQLite configuration
    ├── requirements.txt              # Python dependencies
    ├── README.md                     # Detailed module guide
    ├── DEMO_GUIDE.md                 # Step-by-step demonstration guide
    ├── TECHNICAL_DOCUMENTATION.md    # Architecture & implementation details
    ├── LITERATURE_REVIEW.md          # Literature review & references
    ├── database/
    │   ├── db.py                     # SQLAlchemy engine & session helpers
    │   └── schema.py                 # Star-schema ORM models
    ├── modules/
    │   ├── ingestion.py              # File validation & dataset loading
    │   ├── profiling.py              # Statistical & quality profiling
    │   ├── etl.py                    # Cleaning, encoding, scaling pipeline
    │   ├── warehouse.py              # Star-schema ETL & raw table persistence
    │   ├── olap.py                   # Roll-up, Drill-down, Slice, Dice, Pivot
    │   ├── clustering.py             # K-Means clustering
    │   ├── classification.py         # Decision Tree & Random Forest comparison
    │   ├── association_rules.py      # Apriori association rule mining
    │   ├── mining.py                 # Automated mining task detection
    │   └── reporting.py              # CSV & PDF report generation
    ├── sample_data/                  # Sample datasets & generator script
    ├── scripts/                      # Utility & screenshot scripts
    ├── static/                       # CSS & Plotly dashboard JS
    ├── templates/                    # Bootstrap 5 Jinja2 HTML pages
    └── tests/                        # Unit & end-to-end tests
```

---

## Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/mrudhulareddy411/Automated-Data-Mining-Warehousing-Platform.git
cd Automated-Data-Mining-Warehousing-Platform/automated_data_platform
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run tests
```bash
python -m unittest discover -s tests
```

### 4. Start the application
```bash
python app.py
```

Open your browser at: **`http://127.0.0.1:5050`** *(configurable via the `PORT` environment variable)*.

---

## Documentation

- [Project README (`automated_data_platform/README.md`)](automated_data_platform/README.md)
- [Demonstration Guide (`automated_data_platform/DEMO_GUIDE.md`)](automated_data_platform/DEMO_GUIDE.md)
- [Technical Documentation (`automated_data_platform/TECHNICAL_DOCUMENTATION.md`)](automated_data_platform/TECHNICAL_DOCUMENTATION.md)
- [Literature Review (`automated_data_platform/LITERATURE_REVIEW.md`)](automated_data_platform/LITERATURE_REVIEW.md)
