import pandas as pd
import numpy as np

def generate_profile(df):
    """
    Analyzes DataFrame and produces an in-depth data profiling report:
    - Total rows and columns
    - Column types (numerical, categorical, datetime)
    - Missing values and percentage per column
    - Duplicate rows count
    - Unique values count
    - Summary statistics (mean, std, min, 25%, 50%, 75%, max for numeric; top, freq for categorical)
    - Preview sample (head 10)
    """
    total_rows, total_cols = df.shape
    duplicate_rows = int(df.duplicated().sum())
    
    numerical_cols = []
    categorical_cols = []
    datetime_cols = []
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            numerical_cols.append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            datetime_cols.append(col)
        else:
            # Check if column values can be parsed as dates
            sample_non_null = df[col].dropna().head(20)
            is_date = False
            if len(sample_non_null) > 0 and 'date' in col.lower() or 'time' in col.lower():
                try:
                    pd.to_datetime(sample_non_null, errors='raise')
                    is_date = True
                except Exception:
                    is_date = False
            if is_date:
                datetime_cols.append(col)
            else:
                categorical_cols.append(col)

    # Column level details
    column_details = []
    for col in df.columns:
        n_missing = int(df[col].isna().sum())
        missing_pct = round((n_missing / total_rows) * 100, 2) if total_rows > 0 else 0
        n_unique = int(df[col].nunique())
        
        col_type = "Numerical" if col in numerical_cols else ("DateTime" if col in datetime_cols else "Categorical")
        
        stat_info = {}
        if col in numerical_cols:
            stat_info = {
                'mean': round(float(df[col].mean()), 2) if not df[col].isna().all() else None,
                'std': round(float(df[col].std()), 2) if not df[col].isna().all() else None,
                'min': round(float(df[col].min()), 2) if not df[col].isna().all() else None,
                'max': round(float(df[col].max()), 2) if not df[col].isna().all() else None
            }
        else:
            top_val = df[col].mode().iloc[0] if not df[col].mode().empty else None
            stat_info = {
                'top_value': str(top_val) if top_val is not None else "N/A"
            }
            
        column_details.append({
            'name': col,
            'type': col_type,
            'missing': n_missing,
            'missing_pct': missing_pct,
            'unique_values': n_unique,
            'stats': stat_info
        })
        
    # Statistical summary table
    numeric_summary = {}
    if len(numerical_cols) > 0:
        desc = df[numerical_cols].describe().round(2).to_dict()
        numeric_summary = desc

    # Head 10 records for preview
    preview_df = df.head(10).replace({np.nan: None})
    preview_records = preview_df.to_dict(orient='records')
    
    return {
        'total_rows': total_rows,
        'total_cols': total_cols,
        'duplicate_rows': duplicate_rows,
        'numerical_cols': numerical_cols,
        'categorical_cols': categorical_cols,
        'datetime_cols': datetime_cols,
        'column_details': column_details,
        'numeric_summary': numeric_summary,
        'preview': preview_records,
        'columns': list(df.columns)
    }
