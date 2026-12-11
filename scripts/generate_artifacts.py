"""Generate reproducible model and visual evidence without modifying the core pipeline."""
from pathlib import Path
import sys
import hashlib
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import silhouette_samples
from src.data import load_data, prepare_features
from src.train import train_model
from src.evaluate import evaluate_model
from src.predict import predict

def main():
    points = load_data(str(ROOT / "data/raw/points.csv"))
    features, scaler = prepare_features(points)
    model = train_model(features)
    computed = {"metrics": evaluate_model(model, features), "sample_prediction": predict(model, scaler, -23.55, -46.63)}
    metrics_path = ROOT / "outputs/metrics.json"
    if json.loads(metrics_path.read_text()) != computed:
        raise ValueError("Métricas desatualizadas: execute python main.py antes dos complementos.")
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    models = ROOT / "models"
    models.mkdir(exist_ok=True)
    joblib.dump({"model": model, "scaler": scaler}, models / "kmeans.pkl", compress=3)
    restored = joblib.load(models / "kmeans.pkl")
    assert predict(restored["model"], restored["scaler"], -23.55, -46.63) == predict(model, scaler, -23.55, -46.63)
    centers = scaler.inverse_transform(model.cluster_centers_)
    colors = plt.get_cmap("tab10")(np.arange(model.n_clusters) % 10)
    fig, ax = plt.subplots(figsize=(8, 6))
    for i, color in enumerate(colors):
        selected = points[model.labels_ == i]
        ax.scatter(selected[:,1], selected[:,0], s=26, alpha=.7, color=color, label=f"Cluster {i} ({len(selected)})")
        ax.scatter(centers[i,1], centers[i,0], marker="X", s=130, color=color, edgecolor="black")
    result = predict(model, scaler, -23.55, -46.63)
    center = centers[result["cluster"]]
    ax.scatter(-46.63, -23.55, marker="*", s=200, color="black", label="Ponto de teste", zorder=5)
    ax.plot([-46.63, center[1]], [-23.55, center[0]], "k--", label=f"Distância: {result['distance_km']} km")
    ax.set(title="Regiões de entrega: KMeans", xlabel="Longitude (°)", ylabel="Latitude (°)")
    ax.legend(fontsize=8, loc="best"); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(docs / "clusters.png", dpi=180); plt.close(fig)
    vals = silhouette_samples(features, model.labels_)
    fig, ax = plt.subplots(figsize=(8, 5))
    y = 0
    for i, color in enumerate(colors):
        v = np.sort(vals[model.labels_ == i]); ax.barh(np.arange(y, y+len(v)), v, height=1, color=color, label=f"Cluster {i}")
        y += len(v)+5
    ax.axvline(vals.mean(), linestyle="--", color="black", label=f"Média: {vals.mean():.3f}")
    ax.set(title="Silhouette por amostra", xlabel="Coeficiente silhouette", ylabel="Amostras agrupadas", xlim=(-1,1))
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(docs / "silhouette.png", dpi=180); plt.close(fig)
    files = ["data/raw/points.csv", "outputs/metrics.json", "docs/clusters.png", "docs/silhouette.png", "docs/architecture.png", "models/kmeans.pkl"]
    evidence = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "versions": {name: version(name) for name in ["numpy", "pandas", "scikit-learn", "geopy", "joblib", "matplotlib"]},
        "points": len(points),
        "cluster_counts": {str(i): int((model.labels_ == i).sum()) for i in range(model.n_clusters)},
        "test_point": [-23.55, -46.63],
        "metrics": computed,
        "sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files},
    }
    (ROOT / "outputs/artifacts_manifest.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(computed)

if __name__ == "__main__":
    main()
