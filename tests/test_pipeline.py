import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from src.data import load_data, prepare_features
from src.train import train_model
from src.evaluate import evaluate_model
from src.predict import predict

ROOT = Path(__file__).resolve().parents[1]

class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.points = load_data(str(ROOT / "data/raw/points.csv"))
        cls.features, cls.scaler = prepare_features(cls.points)
        cls.model = train_model(cls.features)

    def test_load_data(self):
        self.assertEqual(self.points.shape, (300, 2))
        self.assertTrue(np.isfinite(self.points).all())

    def test_scaling(self):
        np.testing.assert_allclose(self.features.mean(0), 0, atol=1e-10)
        np.testing.assert_allclose(self.features.std(0), 1)
        np.testing.assert_allclose(self.scaler.inverse_transform(self.features), self.points)

    def test_train(self):
        self.assertEqual(self.model.n_clusters, 5)
        self.assertEqual(self.model.cluster_centers_.shape, (5, 2))

    def test_evaluation(self):
        self.assertEqual(evaluate_model(self.model, self.features),
                         {"inertia": 189.224, "silhouette_score": 0.291, "n_clusters": 5})

    def test_prediction(self):
        self.assertEqual(predict(self.model, self.scaler, -23.55, -46.63),
                         {"cluster": 4, "distance_km": 12.3773})

    def test_centroid_prediction(self):
        center = self.scaler.inverse_transform(self.model.cluster_centers_[[0]])[0]
        self.assertEqual(predict(self.model, self.scaler, *center),
                         {"cluster": 0, "distance_km": 0.0})

    def test_main(self):
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run([sys.executable, str(ROOT / "generate_data.py")], cwd=directory, check=True, capture_output=True)
            subprocess.run([sys.executable, str(ROOT / "main.py")], cwd=directory, check=True, capture_output=True)
            actual = json.loads((Path(directory) / "outputs/metrics.json").read_text())
            expected = json.loads((ROOT / "outputs/metrics.json").read_text())
            self.assertEqual(actual, expected)
