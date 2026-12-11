import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import geopy.distance


def predict(model: KMeans, scaler: StandardScaler, lat: float, lng: float) -> dict:
    """
    Given a point (lat, lng), return the nearest cluster and the distance to its centroid.

    Expected steps:
        1. Normalize the point with the given scaler
        2. Predict the cluster with the model
        3. Retrieve the cluster's centroid (inverting the normalization)
        4. Compute the geodesic distance in km between the point and the centroid

    Parameters:
        model: trained KMeans model
        scaler: StandardScaler used in training (to normalize the input point)
        lat: latitude of the point to classify
        lng: longitude of the point to classify

    Returns:
        Dictionary with the keys:
        - 'cluster': int — index of the nearest cluster
        - 'distance_km': float — distance in km to the centroid (rounded to 4 decimal places)
    """
    point = np.array([[lat, lng]])
    cluster = int(model.predict(scaler.transform(point))[0])
    centroid = scaler.inverse_transform([model.cluster_centers_[cluster]])[0]
    distance = geopy.distance.geodesic((lat, lng), tuple(centroid)).km
    return {"cluster": cluster, "distance_km": round(distance, 4)}
