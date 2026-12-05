
# Credit Card Fraud Detection

An end-to-end machine learning project to identify fraudulent credit card transactions, from exploratory data analysis and model optimisation to API development, Docker containerisation and AWS cloud deployment.

## Project progress

![Project Progress](https://img.shields.io/badge/Progress-70%25-brightgreen?style=for-the-badge)

**██████████████░░░░░░ 70%**

| Phase | Status |
|---|---|
| 1. Setup and data ingestion | ✅ Complete |
| 2. Exploratory data analysis and preprocessing | ✅ Complete |
| 3. Baseline modelling and hyperparameter tuning | ✅ Complete |
| 4. Advanced resampling and model optimisation | ✅ Complete |
| 5. Final model evaluation | ✅ Complete |
| 6. Model serialisation and notebook clean-up | ✅ Complete |
| 7. FastAPI development | ✅ Complete |
| 8. Docker containerisation | 🟡 In progress |
| 9. AWS cloud deployment | ⬜ Pending |
| 10. Portfolio and project finalisation | ⬜ Pending |

**Current focus:** Containerising the completed FastAPI application using Docker to ensure consistent and reproducible execution across environments.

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

## Technology stack

### Machine learning
- Python 3.13.14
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

### Deployment
- Docker (in progress)
- AWS (planned)

### Version control
- Git
- GitHub

## Project structure

This project uses a structured framework inspired by Cookiecutter Data Science, separating datasets, experimentation, trained model artefacts, application source code and automated tests.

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
├── .gitignore
├── GIT_WORKFLOW.md
├── LICENSE
├── progress.md
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/aliallam123/credit-card-fraud-detection.git
cd credit-card-fraud-detection
```

### 2. Create a virtual environment

Python 3.13.14 was used during development and testing.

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

The trained machine learning pipeline generates a decision score using `decision_function()`, which is compared against the saved optimised decision threshold of approximately 0.1792.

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

## Automated testing

The application includes an automated testing suite implemented using Pytest and FastAPI TestClient.

Run all API tests from the project root:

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
| Total | 16 | Passed |

### Latest local test results

![Tests](https://img.shields.io/badge/Tests-16%2F16%20Passed-brightgreen)
![Warnings](https://img.shields.io/badge/Warnings-0-brightgreen)

- Tests passed: 16
- Tests failed: 0
- Warnings: 0
- Dependency conflicts: 0
- Execution time: approximately 2 seconds

Model unavailability is simulated using Pytest monkeypatch, allowing temporary modification of application state without permanently altering the trained model or application code.

The testing suite verifies API behaviour, input validation, prediction outputs and error handling.

## Reproducibility

The project uses pinned dependency versions in `requirements.txt`.

The notebook and API environments have been checked to ensure matching Python and machine learning dependency versions.

The saved machine learning pipeline includes preprocessing and the trained classifier, while the optimised decision threshold is stored separately.

Clean-environment and cross-platform reproducibility will be verified during Docker containerisation.

## Limitations

- The dataset contains only 492 fraudulent transactions.
- Anonymised features limit model interpretability.
- The holdout dataset was previously evaluated during development.
- Random splitting does not measure generalisation to future fraud patterns.
- Decision scores are not calibrated fraud probabilities.
- Automated API tests verify application behaviour rather than overall model generalisation.
- Further testing is required before deployment in a real financial environment.

## Project status

This project is currently under active development.

The machine learning development, model serialisation, FastAPI application and planned automated testing stages are complete.

The next stage is Docker containerisation, followed by AWS cloud deployment, monitoring, security and portfolio finalisation.
