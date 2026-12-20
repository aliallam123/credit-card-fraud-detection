# Credit Card Fraud Detection

An end-to-end machine learning project to identify fraudulent credit card transactions, from exploratory data analysis and model optimisation to a containerised FastAPI service deployed on AWS Lambda with DynamoDB monthly quota protection and a static web frontend.

## Live demo & API

- **Live AWS API (Lambda Function URL, `eu-west-2`):** https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws
- **Swagger UI:** https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws/docs
- **Frontend (GitHub Pages, served from `docs/`):** https://aliallam123.github.io/credit-card-fraud-detection/

## Contents

- [Live demo & API](#live-demo--api)
- [System architecture](#system-architecture)
- [Project progress](#project-progress)
- [Model performance](#model-performance)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Running the API locally](#running-the-api-locally)
- [Running the API with Docker](#running-the-api-with-docker)
- [AWS cloud deployment & web frontend](#aws-cloud-deployment--web-frontend)
- [Deploying a new version of the API](#deploying-a-new-version-of-the-api)
- [Automated testing](#automated-testing)
- [Reproducibility](#reproducibility)
- [Limitations](#limitations)
- [Project status](#project-status)

## System architecture

The diagram below shows how the project moves from model development to AWS deployment and live inference. The same Mermaid source is stored in [`architecture/system-architecture.mmd`](architecture/system-architecture.mmd).

```mermaid
flowchart TB
    %% Credit Card Fraud Detection - system architecture

    subgraph MD["1 · Model development"]
        direction LR
        A1["Credit card<br/>transactions dataset"] --> A2["Preprocessing<br/>RobustScaler on Time and Amount"]
        A2 --> A3["Hybrid resampling<br/>Random undersampling + SMOTE"]
        A3 --> A4["Tuned SVC<br/>GridSearchCV"]
        A4 --> A5["Threshold optimisation<br/>Out-of-fold decision scores"]
    end

    subgraph DEP["2 · AWS deployment"]
        direction LR
        B1["FastAPI application<br/>+ Mangum adapter"] --> B2["Docker image<br/>Dockerfile.lambda"]
        B2 --> B3["Amazon ECR<br/>Private registry"]
        B3 --> B4["AWS Lambda<br/>Container function, eu-west-2"]
    end

    subgraph LIVE["3 · Live inference"]
        direction LR
        C1["GitHub Pages<br/>Static frontend"] --> C2["Lambda Function URL<br/>Public HTTPS endpoint"]
        C2 --> C3["DynamoDB quota check<br/>5,000 requests per month"]
        C3 --> C4["API validation<br/>Pydantic schema"]
        C4 --> C5["Model prediction<br/>Score vs saved threshold"]
        C5 --> C6["Result<br/>Class and decision score"]
    end

    MD -- "Saved model pipeline and threshold" --> DEP
    DEP -- "Serves requests" --> LIVE

    classDef model fill:#EDE9FE,stroke:#7C3AED,stroke-width:1.5px,color:#2E1065
    classDef deploy fill:#FFEDD5,stroke:#EA580C,stroke-width:1.5px,color:#431407
    classDef live fill:#DBEAFE,stroke:#2563EB,stroke-width:1.5px,color:#172554
    classDef store fill:#DCFCE7,stroke:#16A34A,stroke-width:1.5px,color:#052E16

    class A1,A2,A3,A4,A5 model
    class B1,B2,B4 deploy
    class B3 store
    class C1,C2,C4,C5,C6 live
    class C3 store
    style MD fill:#FAF5FF,stroke:#7C3AED,stroke-dasharray:4 3
    style DEP fill:#FFF7ED,stroke:#EA580C,stroke-dasharray:4 3
    style LIVE fill:#EFF6FF,stroke:#2563EB,stroke-dasharray:4 3
```

1. **Model development:** the credit card transactions dataset is explored and prepared in [`notebooks/my-notebook.ipynb`](notebooks/my-notebook.ipynb). `Time` and `Amount` are scaled with `RobustScaler`, the training data is balanced using random undersampling followed by SMOTE, and a Support Vector Classifier is tuned with `GridSearchCV`. The decision threshold is then optimised using out-of-fold decision scores. The fitted pipeline is saved as `models/best_smote.joblib` and the threshold as `models/best_threshold.joblib`.
2. **AWS deployment:** the FastAPI application in `src/main.py` is adapted for Lambda by the Mangum handler in `src/lambda_handler.py`. `Dockerfile.lambda` packages the application with the saved model artefacts into a container image, which is pushed to a private Amazon ECR repository and deployed as the `credit-card-fraud-api` Lambda function in `eu-west-2`.
3. **Live inference:** the static frontend on GitHub Pages sends prediction requests to the public Lambda Function URL. The monthly quota middleware checks and increments an atomic counter in DynamoDB, allowing up to 5,000 requests per month. The transaction is then validated against the Pydantic schema, the model produces a decision score that is compared with the saved threshold, and the classification and decision score are returned to the browser.

## Project progress

![Project Progress](https://img.shields.io/badge/Progress-9%20of%2010%20phases-brightgreen?style=for-the-badge)

**██████████████████░░ Phases 1–9 complete; Phase 10 in progress**

| Phase | Status |
|---|---|
| 1. Setup and data ingestion | ✅ Complete |
| 2. Exploratory data analysis and preprocessing | ✅ Complete |
| 3. Baseline modelling and hyperparameter tuning | ✅ Complete |
| 4. Advanced resampling and model optimisation | ✅ Complete |
| 5. Final model evaluation | ✅ Complete |
| 6. Model serialisation and notebook clean-up | ✅ Complete |
| 7. FastAPI development | ✅ Complete |
| 8. Docker containerisation | ✅ Complete |
| 9. AWS cloud deployment & frontend | ✅ Complete |
| 10. Portfolio and project finalisation | 🟨 In progress |

**Current focus:** Phase 10 portfolio materials.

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

The final model correctly identified 71 of the 98 fraudulent transactions
in the holdout set, missing the remaining 27. It also incorrectly flagged
35 legitimate transactions as fraudulent. This demonstrates the trade-off
between fraud detection recall and false-positive reduction.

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

### Application & frontend development
- FastAPI, Starlette, Pydantic, Uvicorn
- Mangum (ASGI adapter for AWS Lambda)
- HTML5, CSS3, Vanilla JavaScript (`docs/`)

### Automated testing
- Pytest
- FastAPI TestClient
- HTTPX2

### Containerisation & AWS cloud
- Docker (`Dockerfile` and `Dockerfile.lambda`)
- AWS Lambda (`credit-card-fraud-api`, `eu-west-2`, Function URL)
- Amazon ECR (private container registry)
- Amazon DynamoDB (`FraudDetectionMonthlyQuota`, `PROVISIONED` 5 RCU / 5 WCU)
- Amazon CloudWatch Logs (7-day retention)

### Version control
- Git
- GitHub

## Project structure

The project uses a structured framework inspired by Cookiecutter Data Science, separating datasets, experimentation, trained model artefacts, application source code, the static frontend and automated tests.

```text
├── architecture/
│   └── system-architecture.mmd
├── data/
│   ├── processed/
│   └── raw/
├── docs/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── infrastructure/
│   ├── ecr-policy.json
│   ├── quota-role-policy.json
│   └── trust-policy.json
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
│   ├── lambda_handler.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   ├── test_api.py
│   └── test_quota_and_routing.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── Dockerfile.lambda
├── GIT_WORKFLOW.md
├── LICENSE
├── progress.md
├── README.md
├── requirements-api.txt
├── requirements-lambda.txt
└── requirements.txt
```

The production Docker images contain only the API source code, trained model artefacts and runtime dependencies. The dataset, notebooks, static frontend (`docs/`) and automated tests are excluded from the images.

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

## AWS cloud deployment & web frontend

The API is deployed as a containerised AWS Lambda function (`credit-card-fraud-api`) in `eu-west-2` using `Dockerfile.lambda`, `Mangum`, and a public Lambda Function URL (`AuthType: NONE`).

- **Live API base URL:** `https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws`
- **Container registry:** Private Amazon ECR (`credit-card-fraud-api:latest`, `x86_64`)
- **Lambda configuration:** 2,048 MB memory, 30-second timeout, provisioned concurrency disabled, CloudWatch Logs retention set to 7 days
- **Monthly quota protection:** An atomic conditional DynamoDB counter (`FraudDetectionMonthlyQuota`, `PROVISIONED` 5 RCU / 5 WCU, UTC key `YYYY-MM`) enforces a hard limit of **5,000 requests/month**, returning `HTTP 429` once exhausted (and failing closed with `HTTP 503` if DynamoDB is unreachable). The limit resets automatically when the UTC month rolls over.
- **CORS:** Configured via FastAPI `CORSMiddleware` for `https://aliallam123.github.io` and local development (`localhost` / `127.0.0.1`) so browser `OPTIONS` preflight requests do not consume monthly DynamoDB quota.

### Deploying a new version of the API

The following PowerShell commands document how to deploy a new version of the API. They assume the AWS CLI, Docker and Git are installed and that AWS credentials are configured. The AWS identity running them needs the required ECR and Lambda permissions.

Using the Git commit SHA as the image tag makes it easier to identify and roll back to previous versions.

```powershell
# 1. Set deployment variables
$REGION = "eu-west-2"
$ACCOUNT_ID = aws sts get-caller-identity --query Account --output text
$REPOSITORY = "credit-card-fraud-api"
$FUNCTION = "credit-card-fraud-api"
$ECR_URI = "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com/$REPOSITORY"
$TAG = git rev-parse --short HEAD

# 2. Authenticate Docker with Amazon ECR
aws ecr get-login-password --region $REGION |
    docker login --username AWS --password-stdin "$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"

# 3. Build the Lambda container image
docker build --platform linux/amd64 -f Dockerfile.lambda -t "${REPOSITORY}:$TAG" .

# 4. Tag the image for ECR
docker tag "${REPOSITORY}:$TAG" "${ECR_URI}:$TAG"

# 5. Push the image to ECR
docker push "${ECR_URI}:$TAG"

# 6. Update the Lambda function
aws lambda update-function-code `
    --function-name $FUNCTION `
    --image-uri "${ECR_URI}:$TAG" `
    --region $REGION

# 7. Wait for deployment to complete
aws lambda wait function-updated-v2 `
    --function-name $FUNCTION `
    --region $REGION

# 8. Verify the deployed image
aws lambda get-function `
    --function-name $FUNCTION `
    --region $REGION `
    --query 'Configuration.[State,LastUpdateStatus,PackageType]'
```

### Example live request

Both `POST /predict` and `POST /predict/` are supported without redirects:

```bash
curl -X POST "https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws/predict/" \
  -H "Content-Type: application/json" \
  -d '{"Time":0,"V1":0,"V2":0,"V3":0,"V4":0,"V5":0,"V6":0,"V7":0,"V8":0,"V9":0,"V10":0,"V11":0,"V12":0,"V13":0,"V14":0,"V15":0,"V16":0,"V17":0,"V18":0,"V19":0,"V20":0,"V21":0,"V22":0,"V23":0,"V24":0,"V25":0,"V26":0,"V27":0,"V28":0,"Amount":0}'
```

Example response:

```json
{
  "prediction": 0,
  "is_fraud": false,
  "decision_score": -0.9999830129137822
}
```

### Running the web frontend locally

The static frontend in `docs/` requires no build step and connects directly to the live AWS Lambda URL (with an optional toggle to point at `http://127.0.0.1:8000` for local Uvicorn/Docker testing):

```bash
python -m http.server -d docs 5500
```

Then open http://127.0.0.1:5500 in your browser.

## Automated testing

The application includes an automated testing suite implemented using Pytest and FastAPI TestClient.

Run all automated tests locally from the project root:

```bash
python -m pytest -v
```

The tests do not require a running Uvicorn server, AWS credentials, or access to the original dataset.

### Test coverage

| Test category | File | Tests | Status |
|---|---|---:|---|
| Root, health and readiness endpoints | `tests/test_api.py` | 3 | Passed |
| Legitimate and fraudulent predictions | `tests/test_api.py` | 2 | Passed |
| Transaction input validation | `tests/test_api.py` | 9 | Passed |
| Model unavailability | `tests/test_api.py` | 2 | Passed |
| Dual-route `/predict` & `/predict/`, quota middleware & CORS | `tests/test_quota_and_routing.py` | 10 | Passed |
| **Total** | | **26** | **Passed** |

### Latest local test results

![Tests](https://img.shields.io/badge/Tests-26%2F26%20Passed-brightgreen)
![Warnings](https://img.shields.io/badge/Local%20test%20warnings-1-yellow)

- Tests passed: 26
- Tests failed: 0
- Warnings: 1 (an upstream `DeprecationWarning` from FastAPI's telemetry module, which imports the deprecated `opentelemetry._logs` module; it does not cause a test failure)
- Dependency conflicts: 0

Model unavailability and DynamoDB quota states are simulated using Pytest `monkeypatch`, allowing temporary modification of application state without permanently altering the trained model, AWS state, or application code.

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

## Reproducibility

The project uses pinned dependency versions in `requirements.txt`, `requirements-api.txt` (local container), and `requirements-lambda.txt` (AWS Lambda container).

The notebook and API environments have been checked to ensure matching Python and machine learning dependency versions. The saved machine learning pipeline includes preprocessing and the trained classifier, while the optimised decision threshold is stored separately.

The API, Lambda handler, and automated tests have been exercised both in local Python and containerised Linux environments as well as live on AWS Lambda.

## Limitations

- The dataset contains only 492 fraudulent transactions.
- Anonymised features limit model interpretability.
- The holdout dataset was previously evaluated during development.
- Random splitting does not measure generalisation to future fraud patterns.
- Decision scores are not calibrated fraud probabilities.
- Automated API tests verify application behaviour rather than overall model generalisation.
- Further testing and production access controls are required before deployment in a real financial environment.
- The live portfolio API is unauthenticated (`AuthType: NONE`) so recruiters can test it directly; monthly DynamoDB quota enforcement (`5,000` requests/month) protects against runaway model execution, though AWS Budgets notifications do not hard-cap invocations if traffic spikes past free-tier allowances.

## Project status

Phases 1–9 are complete. The AWS Lambda backend, with DynamoDB monthly quota protection, CloudWatch 7-day retention and CORS, is live, and the static web frontend in `docs/` is published on GitHub Pages.

Phase 10 portfolio finalisation is in progress. The system architecture diagram, the API deployment instructions, and the documentation of model performance and limitations have been added.

