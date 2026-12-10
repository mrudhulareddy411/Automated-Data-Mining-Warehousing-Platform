# Technical Documentation: Automated Data Mining & Data Warehousing Platform

**Academic Capstone Project Technical Architecture & Implementation Report**  
**Author:** Final Year Engineering Team | Antigravity AI  
**Technology Stack:** Python 3.13 | Flask 3.1 | SQLAlchemy 2.1 | SQLite | Scikit-learn 1.9 | Mlxtend 0.25 | Bootstrap 5 | Plotly.js | ReportLab 4.4

---

## 1. System Overview & Problem Statement

Modern enterprise intelligence systems require tight integration between data engineering pipelines (ETL), multi-dimensional analytical storage (Data Warehouses), online analytical processing (OLAP), and predictive machine learning. 

This platform addresses the gap where these stages are traditionally fragmented across separate tools by delivering an integrated, web-based platform capable of processing raw tabular data, standardizing it into a relational Star Schema, executing multidimensional OLAP operations, and running automated machine learning engines on real data.

---

## 2. Architecture & Data Flow

```text
[ Raw File Upload (CSV/XLSX) ]
              │
              ▼
    [ modules/ingestion.py ] ──▶ File validation & size verification (<32MB)
              │
              ▼
    [ modules/profiling.py ] ──▶ Type detection, null auditing, statistical distribution
              │
              ▼
       [ modules/etl.py ]    ──▶ Imputation (Mean/Mode), Deduplication, Label Encoding, Scaling
              │
              ▼
   [ modules/warehouse.py ]  ──▶ Populate Star-Schema Database (Fact_Sales + 4 Dimensions)
              │
     ┌────────┴────────────────────────┬──────────────────────────────────┐
     ▼                                 ▼                                  ▼
[ modules/olap.py ]          [ Data Mining Modules ]            [ modules/reporting.py ]
 • Roll-up                     • modules/clustering.py            • Dynamic Plotly Visuals
 • Drill-down                  • modules/classification.py        • CSV Data Exporter
 • Slice                       • modules/association_rules.py     • ReportLab PDF Compiler
 • Dice
 • Pivot Matrix
```

---

## 3. Detailed Module Implementation

### Module 1: Data Ingestion, Profiling & ETL Pipeline
- **File Handling (`modules/ingestion.py`):** Uses Werkzeug `secure_filename()` to sanitize inputs. Enforces `.csv`, `.xlsx`, and `.xls` formats with a 32MB file size ceiling. Handles Latin-1 and UTF-8 encoding fallbacks.
- **Data Profiling (`modules/profiling.py`):** Iterates over DataFrame attributes to classify column data types (Numerical, DateTime, Categorical). Calculates null counts, null percentages, cardinality, five-number summary (Min, 25%, Mean, 75%, Max), and mode values.
- **ETL Transformation (`modules/etl.py`):**
  - *Missing Value Handling:* Supports Mean, Median, Zero, and Drop strategies for numerical columns; Mode imputation for categoricals.
  - *Deduplication:* Prunes exact duplicate records while maintaining an audit trail.
  - *Encoding:* Encodes categorical features via `sklearn.preprocessing.LabelEncoder`.
  - *Feature Scaling:* Applies `StandardScaler` ($z = \frac{x - \mu}{\sigma}$) or `MinMaxScaler` for algorithm convergence.
  - *Persistence:* Writes transformed datasets to `processed/cleaned_dataset.csv`.

---

### Module 2: Star-Schema Data Warehouse Architecture
Defined in `database/schema.py` and implemented via SQLAlchemy ORM on an SQLite database (`database/warehouse.db`):

#### 1. Fact Table (`FactSales`):
- `sales_id` (Integer, Primary Key, Auto-increment)
- `time_id` (Integer, Foreign Key &rarr; `DimTime.time_id`)
- `product_id` (String, Foreign Key &rarr; `DimProduct.product_id`)
- `customer_id` (String, Foreign Key &rarr; `DimCustomer.customer_id`)
- `region_id` (Integer, Foreign Key &rarr; `DimRegion.region_id`)
- `quantity` (Integer)
- `sales_amount` (Float)
- `profit` (Float)

#### 2. Dimension Tables:
- **`DimTime`:** `time_id` (PK), `date`, `day`, `month`, `quarter`, `year`.
- **`DimProduct`:** `product_id` (PK), `product_name`, `category`, `subcategory`.
- **`DimCustomer`:** `customer_id` (PK), `customer_name`, `segment`.
- **`DimRegion`:** `region_id` (PK), `region_name`, `state`, `country`.

**Referential Integrity & Bulk Loading:** `modules/warehouse.py` parses distinct dimension values first, commits them to generate primary keys, and then streams the fact table in 1,000-row batch chunks using `session.bulk_save_objects()`.

---

### Module 3: OLAP Multidimensional Operations Engine (`modules/olap.py`)
All five standard OLAP operations are implemented through parameterized SQL queries using `sqlalchemy.text()` to prevent SQL injection:

1. **Roll-up:** Aggregates granular daily transactions to Quarterly and Yearly sales totals via `GROUP BY dt.year, dt.quarter`.
2. **Drill-down:** Navigates from yearly totals down to quarterly and monthly sub-totals using dynamic `WHERE` filtering (`dt.year = :year AND dt.quarter = :quarter`).
3. **Slice:** Performs a 1-dimensional cross-section filter (e.g. `WHERE dp.category = :val`).
4. **Dice:** Extracts a multi-dimensional subcube across Category, Region, and Customer Segment simultaneously (`WHERE dp.category = :category AND dr.region_name = :region AND dc.segment = :segment`).
5. **Pivot:** Rotates axes to construct a cross-tabulated matrix using Pandas `pivot(index='row_axis', columns='col_axis', values='metric_val')`.

---

### Module 4: Machine Learning & Data Mining Engine
- **K-Means Clustering (`modules/clustering.py`):**
  - Features: Scales selected numerical variables (`Sales`, `Profit`, `Quantity`) using `StandardScaler`.
  - Elbow Method: Tests $k \in [2, 8]$ and records inertia ($\sum (x - c)^2$).
  - Silhouette Coefficient: Computes $\frac{b - a}{\max(a, b)}$ to evaluate cluster cohesion vs. separation.
  - Visualization: Calculates unscaled centroids via `scaler.inverse_transform()` and projects points into 2D scatter coordinates.
- **Predictive Classification (`modules/classification.py`):**
  - Trains a `DecisionTreeClassifier(max_depth=5)` and `RandomForestClassifier(n_estimators=50, max_depth=6)`.
  - Splits data into a 75/25 train/test split.
  - Measures Accuracy, Weighted Precision, Recall, F1-Score, and generates full Confusion Matrices.
- **Apriori Association Rule Mining (`modules/association_rules.py`):**
  - Constructs a binary transaction-item incidence matrix.
  - Generates frequent itemsets with `mlxtend.frequent_patterns.apriori`.
  - Computes rules based on:
    $$\text{Support}(A \rightarrow B) = P(A \cap B)$$
    $$\text{Confidence}(A \rightarrow B) = P(B \mid A) = \frac{\text{Support}(A \cap B)}{\text{Support}(A)}$$
    $$\text{Lift}(A \rightarrow B) = \frac{\text{Support}(A \cap B)}{\text{Support}(A) \times \text{Support}(B)}$$

---

### Module 5: Analytics Dashboard & Reporting Engine
- **Interactive Dashboard (`templates/dashboard.html`):** Queries `Fact_Sales` joined with dimensions to calculate 5 live KPIs in INR (₹): Total Sales, Net Profit, Total Orders, Total Customers, and Average Order Value (AOV).
- **Plotly.js Visualizations (`static/js/dashboard.js`):** Responsive bar, line, and pie charts.
- **ReportLab PDF Exporter (`modules/reporting.py`):** Compiles an executive analytical summary report into a valid `%PDF` binary document containing tables, styled headers, and model performance metrics.
- **CSV Data Exporter:** Streams query results as RFC-4180 compliant CSV files with `Content-Disposition: attachment`.

---

## 4. Verification & Testing

The project maintains a 23-test automated test suite across unit and end-to-end integration tests:
- `test_ingestion.py`: Validates file extensions and loading of 5,200 rows.
- `test_etl.py`: Verifies null imputation, deduplication, and scaling.
- `test_warehouse.py`: Verifies primary/foreign key relationships and aggregate consistency.
- `test_olap.py`: Tests Roll-up, Drill-down, Slice, Dice, and Pivot execution.
- `test_mining.py`: Tests K-Means, Decision Tree, Random Forest, and Apriori rule extraction.
- `test_e2e_workflow.py`: Executes the complete user journey through HTTP requests and asserts database value parity.

All 23 tests pass in under 4 seconds:
```
Ran 23 tests in 3.958s
OK
```
