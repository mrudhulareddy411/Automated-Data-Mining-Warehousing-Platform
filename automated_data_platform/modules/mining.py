from modules.clustering import run_kmeans_clustering
from modules.classification import train_classification_models
from modules.association_rules import run_apriori_mining

def auto_detect_mining_tasks(df):
    """
    Inspects DataFrame columns and recommends suitable algorithms & targets:
    - Numerical columns for clustering
    - Categorical/discrete targets for classification
    - Transaction identifier and item columns for association rules
    """
    col_types = {
        'numeric': df.select_dtypes(include=['number']).columns.tolist(),
        'categorical': df.select_dtypes(include=['object', 'category']).columns.tolist(),
        'datetime': df.select_dtypes(include=['datetime']).columns.tolist()
    }
    
    # Classification candidate targets: categorical or integer columns with 2 to 15 unique values
    cand_targets = []
    for col in df.columns:
        if 'id' in col.lower() or 'date' in col.lower() or 'time' in col.lower():
            continue
        nunique = df[col].nunique()
        if 2 <= nunique <= 15:
            cand_targets.append({'column': col, 'unique_classes': nunique})

    # Clustering candidate features
    cand_clustering_features = [c for c in col_types['numeric'] if 'id' not in c.lower()]

    # Apriori transaction and item candidates
    trans_cand = [c for c in df.columns if any(k in c.lower() for k in ['order', 'trans', 'invoice', 'bill', 'id'])]
    item_cand = [c for c in df.columns if any(k in c.lower() for k in ['product', 'item', 'subcat', 'cat', 'desc'])]

    return {
        'classification_targets': cand_targets,
        'clustering_features': cand_clustering_features,
        'association_trans_cols': trans_cand,
        'association_item_cols': item_cand
    }
