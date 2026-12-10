import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

def run_kmeans_clustering(df, feature_cols=None, n_clusters=3, compute_elbow=True):
    """
    Executes K-Means Clustering on numerical features:
    1. Selects numeric columns or user-specified features.
    2. Imputes any nulls and scales with StandardScaler.
    3. Computes elbow curve (inertias) across k=2..8.
    4. Fits KMeans model for selected n_clusters.
    5. Calculates silhouette score when applicable.
    6. Returns cluster assignments, cluster centroids, profiles, and 2D/3D plot coordinates.
    """
    # 1. Select numeric features
    if not feature_cols:
        num_candidates = df.select_dtypes(include=[np.number]).columns.tolist()
        # Filter out id columns
        feature_cols = [c for c in num_candidates if 'id' not in c.lower() and not c.startswith('_')]
        
    if len(feature_cols) < 2:
        raise ValueError("At least 2 numerical features are required for clustering analysis.")

    X = df[feature_cols].copy().dropna()
    if len(X) < n_clusters:
        raise ValueError(f"Dataset has only {len(X)} records with complete values, cannot form {n_clusters} clusters.")

    # 2. Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 3. Elbow analysis (k=2 to min(8, len(X)-1))
    elbow_data = []
    max_k = min(8, len(X))
    for k in range(2, max_k + 1):
        km_test = KMeans(n_clusters=k, random_state=42, n_init='auto')
        km_test.fit(X_scaled)
        elbow_data.append({'k': k, 'inertia': round(float(km_test.inertia_), 2)})

    # 4. Train final KMeans model
    kmeans = KMeans(n_clusters=int(n_clusters), random_state=42, n_init='auto')
    cluster_labels = kmeans.fit_predict(X_scaled)
    
    # 5. Silhouette score
    sil_score = None
    if len(X) <= 10000 and len(np.unique(cluster_labels)) > 1:
        sil_score = round(float(silhouette_score(X_scaled, cluster_labels)), 3)

    # 6. Cluster profiles
    X['Cluster'] = cluster_labels
    cluster_profiles = []
    
    grouped = X.groupby('Cluster')
    for cluster_id, grp in grouped:
        summary = {
            'cluster_id': int(cluster_id),
            'count': int(len(grp)),
            'percentage': round((len(grp) / len(X)) * 100, 2),
            'means': grp[feature_cols].mean().round(2).to_dict()
        }
        cluster_profiles.append(summary)

    # 7. Coordinate data for interactive plotting (first 2 features for 2D scatter)
    scatter_points = []
    sample_sub = X.head(300) # send sample points for responsiveness
    f1 = feature_cols[0]
    f2 = feature_cols[1]
    f3 = feature_cols[2] if len(feature_cols) > 2 else None
    
    for _, row in sample_sub.iterrows():
        pt = {
            'x': round(float(row[f1]), 2),
            'y': round(float(row[f2]), 2),
            'cluster': int(row['Cluster'])
        }
        if f3:
            pt['z'] = round(float(row[f3]), 2)
        scatter_points.append(pt)

    # Centroids unscaled
    centroids = scaler.inverse_transform(kmeans.cluster_centers_)
    centroid_points = []
    for i, c in enumerate(centroids):
        centroid_points.append({
            'cluster': i,
            'x': round(float(c[0]), 2),
            'y': round(float(c[1]), 2)
        })

    return {
        'status': 'SUCCESS',
        'n_clusters': n_clusters,
        'features_used': feature_cols,
        'silhouette_score': sil_score,
        'elbow_data': elbow_data,
        'cluster_profiles': cluster_profiles,
        'scatter_points': scatter_points,
        'centroids': centroid_points,
        'feature_names': {'x': f1, 'y': f2, 'z': f3}
    }
