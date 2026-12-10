import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder

def train_classification_models(df, target_col, test_size=0.25):
    """
    Trains Decision Tree and Random Forest classifiers on the dataset:
    - Selects target and predictors.
    - Encodes non-numeric categorical variables cleanly.
    - Evaluates: Accuracy, Precision, Recall, F1-Score, Confusion Matrix.
    - Compares Decision Tree vs Random Forest head-to-head.
    """
    if target_col not in df.columns:
        raise ValueError(f"Target column '{target_col}' not found in dataset.")

    # Drop rows where target is null
    work_df = df.dropna(subset=[target_col]).copy()
    
    # Ensure reasonable target classes
    y_raw = work_df[target_col]
    unique_classes = y_raw.nunique()
    if unique_classes < 2:
        raise ValueError(f"Target column '{target_col}' only has {unique_classes} unique class. Minimum 2 classes required.")
    if unique_classes > 20:
        raise ValueError(f"Target column '{target_col}' has {unique_classes} unique values. Classification is unsuitable for continuous or high-cardinality targets.")

    # Prepare features
    # Exclude IDs, target, dates
    exclude_keywords = ['id', 'date', 'time', target_col.lower()]
    feature_cols = []
    for col in work_df.columns:
        if col == target_col:
            continue
        if any(kw in col.lower() for kw in exclude_keywords):
            continue
        feature_cols.append(col)

    if not feature_cols:
        raise ValueError("No suitable predictive feature columns found in dataset.")

    X = work_df[feature_cols].copy()
    
    # Impute and encode features
    label_encoders = {}
    for col in X.columns:
        if not pd.api.types.is_numeric_dtype(X[col]):
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
            label_encoders[col] = le
        else:
            X[col] = X[col].fillna(X[col].median())

    # Encode target if categorical
    target_encoder = LabelEncoder()
    y = target_encoder.fit_transform(y_raw.astype(str))
    classes = [str(c) for c in target_encoder.classes_]

    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=float(test_size), random_state=42, stratify=y if len(np.unique(y)) > 1 else None
    )

    # 1. Decision Tree
    dt_model = DecisionTreeClassifier(max_depth=5, random_state=42)
    dt_model.fit(X_train, y_train)
    dt_preds = dt_model.predict(X_test)
    
    dt_cm = confusion_matrix(y_test, dt_preds)
    dt_metrics = {
        'accuracy': round(float(accuracy_score(y_test, dt_preds)), 4),
        'precision': round(float(precision_score(y_test, dt_preds, average='weighted', zero_division=0)), 4),
        'recall': round(float(recall_score(y_test, dt_preds, average='weighted', zero_division=0)), 4),
        'f1_score': round(float(f1_score(y_test, dt_preds, average='weighted', zero_division=0)), 4),
        'confusion_matrix': dt_cm.tolist(),
        'feature_importances': dict(zip(feature_cols, [round(float(v), 4) for v in dt_model.feature_importances_]))
    }

    # 2. Random Forest
    rf_model = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=42)
    rf_model.fit(X_train, y_train)
    rf_preds = rf_model.predict(X_test)
    
    rf_cm = confusion_matrix(y_test, rf_preds)
    rf_metrics = {
        'accuracy': round(float(accuracy_score(y_test, rf_preds)), 4),
        'precision': round(float(precision_score(y_test, rf_preds, average='weighted', zero_division=0)), 4),
        'recall': round(float(recall_score(y_test, rf_preds, average='weighted', zero_division=0)), 4),
        'f1_score': round(float(f1_score(y_test, rf_preds, average='weighted', zero_division=0)), 4),
        'confusion_matrix': rf_cm.tolist(),
        'feature_importances': dict(zip(feature_cols, [round(float(v), 4) for v in rf_model.feature_importances_]))
    }

    # Comparison summary
    comparison = {
        'metric_names': ['Accuracy', 'Precision', 'Recall', 'F1-Score'],
        'decision_tree': [dt_metrics['accuracy'], dt_metrics['precision'], dt_metrics['recall'], dt_metrics['f1_score']],
        'random_forest': [rf_metrics['accuracy'], rf_metrics['precision'], rf_metrics['recall'], rf_metrics['f1_score']]
    }

    return {
        'target_col': target_col,
        'classes': classes,
        'features_used': feature_cols,
        'train_samples': len(X_train),
        'test_samples': len(X_test),
        'decision_tree': dt_metrics,
        'random_forest': rf_metrics,
        'comparison': comparison
    }
