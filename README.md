# MLOps Pipeline — Delivery Region Clustering

**UTFPR | Data Science Specialization | Performance Assessment**

Modular implementation of a Machine Learning pipeline for clustering geographic points with KMeans. The project preserves the contract of the proposed exercise and includes a complementary layer of automation, tests, traceability and results documentation.

**GitHub:** [fvando/mlops-pipeline](https://github.com/fvando/mlops-pipeline)

[PDF Report](docs/relatorio.pdf) · [Word Report](docs/relatorio.docx) · [HTML Dashboard](docs/dashboard.html) · [Notebook](notebooks/analysis.ipynb) · [Metrics JSON](outputs/metrics.json)

## 1. Objective and scope

The exercise consists of transforming the monolithic code presented in the instructor's notebook into four modules with independent responsibilities, using the structure of the [Cookiecutter template](https://github.com/weslleymoura/mlops-template).

The solution keeps the functions, the `main.py` orchestrator, the JSON format and the reference parameters. The supplementary items are not part of the original requirements; they were added to make it easier to reproduce, maintain, validate and visualize the work.

| Required | Supplementary |
|---|---|
| Loading, normalization, training, evaluation and prediction | Unit and integration tests |
| Running with `main.py` | Full orchestration with `run_pipeline.py` |
| Generating `outputs/metrics.json` | Charts, serialized model and manifest |
| Public repository `mlops-pipeline` | Word/PDF reports, notebook and dashboard |
| Submitting the GitHub identifier | Diagrams, Docker and GitHub Actions |

## 2. Architecture

### Machine Learning pipeline

![Pipeline architecture](docs/architecture.svg)

### Complete MLOps solution

![Complete architecture](docs/architecture-mlops.svg)

The diagrams are available as [editable DOT](docs/architecture.dot), [SVG](docs/architecture.svg) and [PNG](docs/architecture.png), as well as the complete version in [DOT](docs/architecture-mlops.dot), [SVG](docs/architecture-mlops.svg) and [PNG](docs/architecture-mlops.png).

## 3. Repository structure

```text
mlops-pipeline/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   └── raw/
│       ├── .gitkeep
│       └── points.csv
├── docs/
│   ├── architecture.dot
│   ├── architecture.png
│   ├── architecture.svg
│   ├── architecture-mlops.dot
│   ├── architecture-mlops.png
│   ├── architecture-mlops.svg
│   ├── clusters.png
│   ├── silhouette.png
│   ├── relatorio-template.docx
│   ├── relatorio.docx
│   ├── relatorio.pdf
│   └── dashboard.html
├── models/
│   └── kmeans.pkl
├── notebooks/
│   └── analysis.ipynb
├── outputs/
│   ├── .gitkeep
│   ├── artifacts_manifest.json
│   └── metrics.json
├── scripts/
│   ├── generate_artifacts.py
│   ├── generate_report.py
│   └── generate_dashboard.py
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── train.py
│   ├── evaluate.py
│   └── predict.py
├── tests/
│   └── test_pipeline.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── generate_data.py
├── main.py
├── run_pipeline.py
├── requirements.txt
├── requirements-extras.txt
└── README.md
```

## 4. Methodology

The dataset contains 300 synthetic latitude/longitude points, centered on the São Paulo region. The generation uses seed 42, means -23.55 and -46.63 and standard deviation 0.15. The two variables are normalized with StandardScaler and used to train KMeans with five clusters and random_state=42.

| Module | Function | Responsibility |
|---|---|---|
| data.py | load_data(filepath) | Load the coordinates from the CSV into an N × 2 array. |
| data.py | prepare_features(points) | Normalize the features and return the scaler. |
| train.py | train_model(features, n_clusters=5, random_state=42) | Train and return the KMeans model. |
| evaluate.py | evaluate_model(model, features) | Compute inertia, silhouette and number of clusters. |
| predict.py | predict(model, scaler, lat, lng) | Predict the cluster and compute the geodesic distance to the centroid. |

The test point is (-23.55, -46.63). The prediction uses the same scaler as training; the centroid is converted back to the original coordinates before the distance calculation.

## 5. Installation

Recommended: **Python 3.12 (64-bit)**, Git and a terminal. Python 3.10 is not compatible with all the pinned versions. Docker and the VS Code Jupyter extension are optional.

Clone the repository if you don't already have a copy:

```bash
git clone https://github.com/fvando/mlops-pipeline.git
cd mlops-pipeline
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-extras.txt
```

### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-extras.txt
```

In VS Code, select the interpreter from the `.venv` folder with **Python: Select Interpreter**. To run only the required activity, install just `requirements.txt`.

## 6. Running the project

### Full run (recommended)

From the repository root, with the virtual environment active:

```bash
python run_pipeline.py
```

The orchestrator uses the same Python interpreter and stops the sequence if any step fails.

```mermaid
flowchart TD
    A[Generate CSV] --> B[main.py]
    B --> C[metrics.json]
    C --> D[Generate charts, model and manifest]
    D --> E[Run tests]
    E -->|Passed| F[Generate Word and PDF]
    E -->|Failed| X[Stop]
    F --> G[Generate HTML dashboard]
```

### Minimum run required by the instructor

```bash
python -m pip install -r requirements.txt
python generate_data.py
python main.py
```

### Running the supplementary steps individually

After generating the data and running `main.py`:

```bash
python scripts/generate_artifacts.py
python -m unittest discover -s tests -v
python scripts/generate_report.py
python scripts/generate_dashboard.py
```

Running the generators individually does not state that the tests passed. Prefer the orchestrator to produce evidence of a validated run.

## 7. Reference results

Results reproduced by running the model:

| Metric | Reference | Obtained in validation |
|---|---:|---:|
| Inertia | 189.224 | 189.224 |
| Silhouette score | 0.291 | 0.291 |
| Number of clusters | 5 | 5 |
| Predicted cluster | 4 | 4 |
| Distance to centroid (km) | 12.3773 | 12.3773 |

The `outputs/metrics.json` file is computed by the pipeline, not filled in manually:

```json
{
  "metrics": {
    "inertia": 189.224,
    "silhouette_score": 0.291,
    "n_clusters": 5
  },
  "sample_prediction": {
    "cluster": 4,
    "distance_km": 12.3773
  }
}
```

### Point distribution

| Cluster | Points | Percentage |
|---|---:|---:|
| 0 | 35 | 11.7% |
| 1 | 69 | 23.0% |
| 2 | 53 | 17.7% |
| 3 | 67 | 22.3% |
| 4 | 76 | 25.3% |
| Total | 300 | 100% |

![Clusters and centroids](docs/clusters.png)

![Silhouette per sample](docs/silhouette.png)

## 8. Evidence and artifacts

| Artifact | Purpose |
|---|---|
| [points.csv](data/raw/points.csv) | Synthetic dataset generated by the pipeline. |
| [metrics.json](outputs/metrics.json) | Required output for grading. |
| [artifacts_manifest.json](outputs/artifacts_manifest.json) | UTC date, versions, counts and SHA-256 hashes. |
| [kmeans.pkl](models/kmeans.pkl) | Trained model and scaler serialized with joblib. |
| [analysis.ipynb](notebooks/analysis.ipynb) | Independent analysis, visualization and metric comparison. |
| [relatorio.docx](docs/relatorio.docx) | Editable academic report. |
| [relatorio.pdf](docs/relatorio.pdf) | Report for reference. |
| [relatorio-template.docx](docs/relatorio-template.docx) | Permanent base for customizing the report. |
| [dashboard.html](docs/dashboard.html) | HTML panel with results, charts, architectures and links. |

The dashboard is static and embeds the images, so it can be opened in a browser without a server. Relative links to other files work as long as the project structure is preserved. Viewing the HTML may require downloading the file when browsing directly on GitHub. GitHub Pages is a publishing option, but it is not required and is not configured in this project.

The notebook must be run separately with the `.venv` kernel, after generating the data and metrics. The diagrams are static and can be edited with Graphviz.

### Regeneration and traceability

The artifacts script checks that the recomputed metrics match the current JSON, then records the hashes of the data, metrics, charts, original architecture and model. The report and the dashboard validate these hashes before using the evidence. The manifest is a local consistency check, not a digital signature.

The serialized model contains the KMeans model and the scaler needed for prediction. Only load trusted joblib files; deserializing untrusted files is unsafe.

To permanently edit the report, change the static text and formatting in the template, preserving the structure and the paragraphs identified by the generator. The Word and PDF outputs are overwritten. Close the documents before regenerating them on Windows. The PDF uses the same content but is rendered by ReportLab and does not necessarily replicate all of Word's advanced formatting.

## 9. Tests

```bash
python -m unittest discover -s tests -v
```

| Test | Validation |
|---|---|
| test_load_data | Dimensions and finite values. |
| test_scaling | Mean, standard deviation and inverse transform. |
| test_train | Number of clusters and shape of the centroids. |
| test_evaluation | Reference metrics. |
| test_prediction | Cluster and distance of the test point. |
| test_centroid_prediction | Zero distance to the centroid. |
| test_main | Full run in a temporary directory. |

In local validation, all seven tests passed. A new run should be performed after changing parameters, data or dependencies.

## 10. Docker (optional)

```powershell
docker build -t mlops-pipeline .
docker run --rm -v "${PWD}/outputs:/app/outputs" mlops-pipeline
```

The container uses Python 3.12 and runs only the data generation and the required pipeline. The volume preserves the JSON. It does not run report generation or the dashboard. If you use Docker to update the JSON, regenerate the evidence in the local environment before generating supplementary documentation.

## 11. Continuous Integration (CI)

The [workflow](.github/workflows/ci.yml) is triggered on pushes and pull requests to the `main` branch. It runs on Ubuntu with Python 3.12, installs the main dependencies, generates the data, runs the pipeline, runs the tests and publishes `metrics.json` as a run artifact.

CI validates the required core. It does not automatically generate or publish the reports, the dashboard or GitHub Pages. Check the **Actions** tab after publishing to verify the actual run status.

## 12. Dependencies

| Dependency | Version | Use |
|---|---|---|
| numpy | 2.3.5 | Arrays and synthetic generation |
| pandas | 2.2.3 | CSV and data manipulation |
| scikit-learn | 1.8.0 | StandardScaler, KMeans and metrics |
| geopy | 2.5.0 | Geodesic distance |
| matplotlib | 3.10.8 | Charts |
| joblib | 1.5.3 | Serialization |
| ipykernel | 7.4.0 | Notebook kernel |
| python-docx | 1.2.0 | Word generation |
| reportlab | 4.4.9 | PDF generation |

The first four are listed in `requirements.txt`; the rest are supplementary and listed in `requirements-extras.txt`.

## 13. Limitations and interpretation

- Inertia: sum of squared distances to the centroids in the normalized space.
- Silhouette: measures cohesion and separation between groups; 0.291 indicates limited separation and does not represent accuracy.
- The data is synthetic and the metrics are computed on the set used for training.
- The distances are geodesic, not road distances.
- The study demonstrates modularization and reproducibility, not real logistics optimization or deployment of an inference service.

## 14. Submission and automatic grading

The instructor requires the public repository `mlops-pipeline`, the `main` branch and access to the result:

[JSON for automatic grading](https://raw.githubusercontent.com/fvando/mlops-pipeline/main/outputs/metrics.json)

Before submitting:

- Run `python run_pipeline.py` and check the metrics and the tests.
- Check with `git status` that the required files are present and the virtual environment is not included.
- Publish the files to the main branch.
- Confirm public access to the JSON.
- Tell the instructor the username **fvando** and the repository address.

## References

- Video 054 — Performance Assessment, assignment statement and activity demonstration.
- [Instructor's Cookiecutter template](https://github.com/weslleymoura/mlops-template).
- [Scikit-learn — documentation](https://scikit-learn.org/stable/).
- [GeoPy — documentation](https://geopy.readthedocs.io/).
