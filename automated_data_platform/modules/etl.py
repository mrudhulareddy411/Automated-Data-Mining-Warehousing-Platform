import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from config import Config

def execute_etl(df, missing_strategy='mean', remove_dups=True, encode_cats=False, scale_numerics=False, scaling_method='standard'):
    """
    Executes ETL cleaning pipeline:
    1. Missing value handling (mean, median, mode, or drop)
    2. Removing duplicate rows
    3. Categorical encoding (Label Encoding for categories)
    4. Numerical scaling (StandardScaler or MinMaxScaler)
    5. Returns transformed DataFrame and audit report.
    """
    clean_df = df.copy()
    initial_rows = len(clean_df)
    log = []
    
    # 1. Duplicates
    if remove_dups:
        dups_count = int(clean_df.duplicated().sum())
        clean_df = clean_df.drop_duplicates()
        log.append(f"Removed {dups_count} duplicate rows. Remaining: {len(clean_df)} rows.")
    
    # 2. Missing Values
    missing_count_before = int(clean_df.isna().sum().sum())
    if missing_count_before > 0:
        if missing_strategy == 'drop':
            clean_df = clean_df.dropna()
            log.append(f"Dropped rows with missing values. Remaining: {len(clean_df)} rows.")
        else:
            for col in clean_df.columns:
                if clean_df[col].isna().sum() > 0:
                    if pd.api.types.is_numeric_dtype(clean_df[col]):
                        if missing_strategy == 'mean':
                            val = clean_df[col].mean()
                            clean_df[col] = clean_df[col].fillna(val)
                            log.append(f"Imputed missing in numeric column '{col}' with mean ({round(val, 2)}).")
                        elif missing_strategy == 'median':
                            val = clean_df[col].median()
                            clean_df[col] = clean_df[col].fillna(val)
                            log.append(f"Imputed missing in numeric column '{col}' with median ({round(val, 2)}).")
                        elif missing_strategy == 'zero':
                            clean_df[col] = clean_df[col].fillna(0)
                            log.append(f"Imputed missing in numeric column '{col}' with 0.")
                    else:
                        # Categorical mode
                        mode_vals = clean_df[col].mode()
                        mode_val = mode_vals.iloc[0] if not mode_vals.empty else "Unknown"
                        clean_df[col] = clean_df[col].fillna(mode_val)
                        log.append(f"Imputed missing in categorical column '{col}' with mode ('{mode_val}').")
    else:
        log.append("No missing values found in dataset.")

    # 3. Categorical Encoding (if requested)
    encoded_columns = {}
    if encode_cats:
        for col in clean_df.select_dtypes(include=['object', 'category']).columns:
            # Exclude ID or date columns if obvious
            if 'id' not in col.lower() and 'date' not in col.lower():
                le = LabelEncoder()
                clean_df[f"{col}_encoded"] = le.fit_transform(clean_df[col].astype(str))
                encoded_columns[col] = list(le.classes_)[:10]  # sample mapping
        log.append(f"Encoded categorical features: {list(encoded_columns.keys())}")

    # 4. Numerical Scaling (if requested)
    scaled_columns = []
    if scale_numerics:
        numeric_cols = clean_df.select_dtypes(include=[np.number]).columns
        # Do not scale IDs or encoded columns
        features_to_scale = [c for c in numeric_cols if not c.endswith('_id') and not c.endswith('_encoded') and c.lower() != 'id']
        if features_to_scale:
            scaler = StandardScaler() if scaling_method == 'standard' else MinMaxScaler()
            scaled_vals = scaler.fit_transform(clean_df[features_to_scale])
            for i, c in enumerate(features_to_scale):
                clean_df[f"{c}_scaled"] = scaled_vals[:, i]
                scaled_columns.append(f"{c}_scaled")
            log.append(f"Scaled {len(features_to_scale)} numerical features using {scaling_method} scaling.")

    # Save cleaned copy
    os.makedirs(Config.PROCESSED_FOLDER, exist_ok=True)
    cleaned_filename = "cleaned_dataset.csv"
    saved_path = os.path.join(Config.PROCESSED_FOLDER, cleaned_filename)
    clean_df.to_csv(saved_path, index=False)
    
    return {
        'success': True,
        'saved_path': saved_path,
        'initial_rows': initial_rows,
        'final_rows': len(clean_df),
        'columns': list(clean_df.columns),
        'preview': clean_df.head(10).replace({np.nan: None}).to_dict(orient='records'),
        'log': log
    }
