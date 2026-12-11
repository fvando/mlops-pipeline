import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


def evaluate_model(model: KMeans, features: np.ndarray) -> dict:
    """
    Evaluate the trained model and return a dictionary with the metrics.

    Parameters:
        model: trained KMeans model
        features: normalized numpy array used in training

    Returns:
        Dictionary with the keys:
        - 'inertia': float — sum of squared distances to the nearest centroid
        - 'silhouette_score': float — cluster quality (between -1 and 1, higher is better)
        - 'n_clusters': int — number of clusters in the model
    """
    return {
        "inertia": round(float(model.inertia_), 4),
        "silhouette_score": round(float(silhouette_score(features, model.labels_)), 4),
        "n_clusters": int(model.n_clusters),
    }
