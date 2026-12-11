import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from typing import Tuple


def load_data(filepath: str) -> np.ndarray:
    """
    Load lat/lng points from a CSV file.

    The CSV must have 'lat' and 'lng' columns.
    Returns a numpy array of shape (n, 2).

    Parameters:
        filepath: path to the CSV file

    Returns:
        np.ndarray of shape (n, 2)
    """
    return pd.read_csv(filepath)[["lat", "lng"]].to_numpy(dtype=float)


def prepare_features(points: np.ndarray) -> Tuple[np.ndarray, StandardScaler]:
    """
    Normalize the features using StandardScaler.

    Parameters:
        points: numpy array of shape (n, 2) with lat/lng

    Returns:
        Tuple (normalized_features, scaler)
        The scaler must be kept to invert the transformation later.
    """
    scaler = StandardScaler()
    features = scaler.fit_transform(points)
    return features, scaler
