import numpy as np
from sklearn.cluster import KMeans


def train_model(features: np.ndarray, n_clusters: int = 5, random_state: int = 42) -> KMeans:
    """
    Train a KMeans model with the given features.

    Parameters:
        features: normalized numpy array of shape (n, 2)
        n_clusters: desired number of clusters
        random_state: seed for reproducibility

    Returns:
        Trained KMeans model
    """
    model = KMeans(n_clusters=n_clusters, random_state=random_state)
    return model.fit(features)
