# Credit Card Fraud Detection

An end-to-end machine learning project to identify fraudulent credit card transactions, from exploratory data analysis and model optimisation to API development, Docker containerisation and planned AWS cloud deployment.

## Project progress

![Project Progress](https://img.shields.io/badge/Progress-75%25-brightgreen?style=for-the-badge)

**███████████████░░░░░ 75%**

| Phase | Status |
|---|---|
| 1. Setup and data ingestion | ✅ Complete |
| 2. Exploratory data analysis and preprocessing | ✅ Complete |
| 3. Baseline modelling and hyperparameter tuning | ✅ Complete |
| 4. Advanced resampling and model optimisation | ✅ Complete |
| 5. Final model evaluation | ✅ Complete |
| 6. Model serialisation and notebook clean-up | ✅ Complete |
| 7. FastAPI development | ✅ Complete |
| 8. Docker containerisation | 🟡 Implementation complete, final commit pending |
| 9. AWS cloud deployment | ⬜ Pending |
| 10. Portfolio and project finalisation | ⬜ Pending |

**Current focus:** Finalise and push the Docker configuration and documentation, then begin AWS cloud deployment.

[View detailed project progress tracker](progress.md)

## Model performance

The dataset contains 284,807 credit card transactions, of which only 492 (0.17%) are fraudulent.

The final model uses a combination of random undersampling, SMOTE oversampling, a Support Vector Classifier and decision threshold optimisation.

| Metric | Baseline SVC | Final model |
|---|---:|---:|
| Precision | 0.3246 | 0.6698 |
| Recall | 0.6327 | 0.7245 |
| F1 score | 0.4291 | 0.6961 |
| Average precision | 0.4454 | 0.6654 |
| False positives | 129 | 35 |
| Fraudulent transactions detected | 62 | 71 |

The final model achieved approximately a **62% relative improvement in F1 score** over the baseline model.

The holdout set was used during model development, so these results should not be interpreted as a fully independent estimate of future production performance.

## Technology stack

### Machine learning
- Python 3.13
- NumPy
- Pandas
- Scikit-learn
- Imbalanced-learn
- SciPy
- Joblib

### Data analysis and visualisation
- Jupyter Notebook
- Matplotlib
- Seaborn

### Application development
- FastAPI
- Uvicorn
- Pydantic
- Starlette

### Automated testing
- Pytest
- FastAPI TestClient
- HTTPX2

### Containerisation and deployment
- Docker
- AWS (planned)

### Version control
- Git
- GitHub

## Project structure

The project uses a structured framework inspired by Cookiecutter Data Science, separating datasets, experimentation, trained model artefacts, application source code and automated tests.

```text
├── data/
│   ├── processed/
│   └── raw/
├── models/
│   ├── best_smote.joblib
│   └── best_threshold.joblib
├── notebooks/
│   └── my-notebook.ipynb
├── src/
│   ├── data/
│   ├── features/
│   ├── models/
│   ├── visualisation/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── GIT_WORKFLOW.md
├── LICENSE
├── progress.md
├── README.md
├── requirements-api.txt
└── requirements.txt
```

The production Docker image contains the API source code, trained model artefacts and runtime dependencies. The dataset, notebooks and automated tests are excluded from the production image.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/aliallam123/credit-card-fraud-detection.git
cd credit-card-fraud-detection
```

### 2. Create a virtual environment

Python 3.13.14 was used during local development and testing.

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Activate the environment on Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

Project dependency versions are pinned to improve reproducibility and maintain compatibility with the serialised machine learning model.

Verify dependency compatibility:

```bash
python -m pip check
```

### 4. Prepare the dataset

Place `creditcard.csv` in `data/raw/` if reproducing the model training notebook.

The raw dataset is excluded from Git due to its size. The trained model and optimised decision threshold are included in the repository, so retraining is not required to run the API or automated tests.

## Running the API locally

From the project root, run:

```bash
python -m uvicorn src.main:app --reload
```

### API endpoints

| Method | Endpoint | Description | Status |
|---|---|---|---|
| GET | `/` | API information | Available |
| GET | `/health` | Application health check | Available |
| GET | `/ready` | Model and threshold readiness check | Available |
| POST | `/predict/` | Fraud prediction | Available |

### API documentation

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Prediction endpoint

The prediction endpoint accepts 30 numerical transaction features:

- `Time`: elapsed time in seconds from the first transaction in the dataset.
- `V1` to `V28`: anonymised PCA-transformed features.
- `Amount`: transaction amount.

Incoming transactions are validated using Pydantic before being converted into a single-row Pandas DataFrame.

The trained machine learning pipeline generates a decision score using `decision_function()`, which is compared against the saved optimised decision threshold of approximately `0.1792`.

Example response:

```json
{
  "prediction": 1,
  "is_fraud": true,
  "decision_score": 9.305045918574434
}
```

Prediction classes:

- `0`: predicted legitimate transaction.
- `1`: predicted fraudulent transaction.

The decision score represents the model's decision function output, not a calibrated fraud probability.

### Input validation and error handling

The API implements the following validation and error handling mechanisms:

- All 30 transaction features are required.
- Time and Amount must be non-negative.
- Negative PCA feature values are accepted.
- Invalid numerical values, NaN and infinity are rejected.
- Unexpected fields are rejected.
- Invalid transaction inputs return HTTP 422.
- Model or threshold unavailability returns HTTP 503.
- The health endpoint remains independent of model readiness.

## Running the API with Docker

The API is packaged into a Docker image based on `python:3.13-slim`. The image includes the pinned runtime dependencies, application source code and trained model artefacts.

The container runs FastAPI using Uvicorn on port `8000` and uses a dedicated non-root `app` user (UID 100).

### 1. Build the image

Run from the project root:

```bash
docker build -t credit-card-fraud-api .
```

### 2. Start the container

```bash
docker run -d --name fraud-api -p 8000:8000 credit-card-fraud-api
```

The API is now available at:

- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Readiness check: http://localhost:8000/ready

### 3. Inspect the running container

```bash
docker ps
docker logs --tail 20 fraud-api
docker exec fraud-api id
```

The final command verifies the runtime user. The expected output identifies UID `100` and user `app`.

### 4. Stop and remove the container

```bash
docker stop fraud-api
docker rm fraud-api
```

### Docker image inspection

Useful commands:

```bash
docker image ls credit-card-fraud-api
docker history credit-card-fraud-api
```

In the current local build, Docker reported 664 MB of local disk usage and 152 MB of image content size. These are different Docker storage measurements. The largest layer in the image history was the 378 MB runtime dependency installation layer, reflecting the scientific Python and machine learning libraries.

The image was reviewed for potential size optimisation. No dependencies were removed because they are required by the application and saved model environment.

## Automated testing

The application includes an automated testing suite implemented using Pytest and FastAPI TestClient.

Run all API tests locally from the project root:

```bash
python -m pytest tests/test_api.py -v
```

The tests do not require a running Uvicorn server or access to the original dataset.

### Test coverage

| Test category | Tests | Status |
|---|---:|---|
| Root, health and readiness endpoints | 3 | Passed |
| Legitimate and fraudulent predictions | 2 | Passed |
| Transaction input validation | 9 | Passed |
| Model unavailability | 2 | Passed |
| **Total** | **16** | **Passed** |

### Latest local test results

![Tests](https://img.shields.io/badge/Tests-16%2F16%20Passed-brightgreen)
![Warnings](https://img.shields.io/badge/Local%20test%20warnings-0-brightgreen)

- Tests passed: 16
- Tests failed: 0
- Warnings: 0
- Dependency conflicts: 0
- Execution time: approximately 2 seconds

Model unavailability is simulated using Pytest monkeypatch, allowing temporary modification of application state without permanently altering the trained model or application code.

### Running the automated tests inside Docker

The production image deliberately excludes the `tests/` directory and testing dependencies. The following commands mount the local tests into a temporary container and install the testing tools there. The `--user root` override applies only to this disposable test container so it can install the test packages; the actual API container continues to run as the non-root `app` user.

PowerShell:

```powershell
docker run --rm `
  --user root `
  --mount "type=bind,source=$((Resolve-Path .\tests).Path),target=/app/tests,readonly" `
  --entrypoint sh `
  credit-card-fraud-api `
  -c "pip install --no-cache-dir pytest httpx2==2.18.0 && python -m pytest -q"
```

Linux or macOS:

```bash
docker run --rm \
  --user root \
  --mount "type=bind,source=$(pwd)/tests,target=/app/tests,readonly" \
  --entrypoint sh \
  credit-card-fraud-api \
  -c "pip install --no-cache-dir pytest httpx2==2.18.0 && python -m pytest -q"
```

The latest run against the updated non-root production image passed all 16 tests. It reported one upstream OpenTelemetry deprecation warning from FastAPI telemetry; this did not cause a test failure.

## Reproducibility

The project uses pinned dependency versions in `requirements.txt` and a separate `requirements-api.txt` for the production container.

The notebook and API environments have been checked to ensure matching Python and machine learning dependency versions. The saved machine learning pipeline includes preprocessing and the trained classifier, while the optimised decision threshold is stored separately.

The API and automated tests have been run inside Docker's Linux environment. This verifies execution in the containerised Linux environment, but the project has not yet been independently tested on a separate physical machine or CI runner.

## Limitations

- The dataset contains only 492 fraudulent transactions.
- Anonymised features limit model interpretability.
- The holdout dataset was previously evaluated during development.
- Random splitting does not measure generalisation to future fraud patterns.
- Decision scores are not calibrated fraud probabilities.
- Automated API tests verify application behaviour rather than overall model generalisation.
- Further testing is required before deployment in a real financial environment.
- The API has not yet been deployed to AWS or configured with production cloud security, monitoring or access controls.

## Project status

The machine learning development, model serialisation, FastAPI application, automated testing and Docker containerisation implementation are complete.

The final Git commit/push is the remaining task before AWS cloud deployment. The next major phase is to publish the container image to a registry, deploy the API to AWS, and configure monitoring and basic API security.
