<div align="center">

# Credit Card Fraud Detection

### An end-to-end machine learning project, from imbalanced transaction data to a live fraud prediction API on AWS

<p>
  <a href="https://aliallam123.github.io/credit-card-fraud-detection/"><img src="https://img.shields.io/badge/%E2%96%B6%20Try%20the%20Live%20Demo-2563EB?style=for-the-badge&logo=githubpages&logoColor=white" alt="Try the Live Demo" height="40"></a>
  &nbsp;
  <a href="https://5uai3v5zgutw4e4bp7qbbralo40xslwo.lambda-url.eu-west-2.on.aws/docs"><img src="https://img.shields.io/badge/API%20Docs%20(Swagger)-6B7280?style=for-the-badge&logo=fastapi&logoColor=white" alt="API Docs (Swagger)" height="40"></a>
</p>

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white) ![AWS Lambda](https://img.shields.io/badge/AWS%20Lambda-FF9900?logo=awslambda&logoColor=white) ![Tests](https://img.shields.io/badge/Tests-26%2F26%20passed-brightgreen) ![Progress](https://img.shields.io/badge/Repository-Complete-brightgreen) ![Licence](https://img.shields.io/badge/Licence-MIT-blue)

<br />

<p>
  <a href="https://aliallam123.github.io/credit-card-fraud-detection/">
    <img src="docs/assets/fraud-detection-demo.gif" alt="Live demonstration of the Credit Card Fraud Detection web app classifying a legitimate transaction and a fraudulent transaction via the AWS Lambda API" width="860" />
  </a>
</p>

</div>

Fraud is rare, and that is exactly what makes it hard to detect. In the dataset behind this project, only **492 of 284,807 credit card transactions (0.17%)** are fraudulent, so a model that simply labels every transaction as legitimate would be right more than 99.8% of the time and still catch no fraud at all.

This project takes on that imbalance properly. It explores the data, balances the training set with random undersampling and SMOTE, tunes a Support Vector Classifier and optimises its decision threshold. The trained model is then served by a **FastAPI** application, packaged with **Docker**, and deployed as a container image on **AWS Lambda** behind a public Function URL. A monthly request cap tracked in **Amazon DynamoDB** keeps usage under control, and a static web frontend on **GitHub Pages** lets anyone submit a transaction and see the prediction returned by the live model.

> **Try it yourself:** open the [live demo](https://aliallam123.github.io/credit-card-fraud-detection/), load the legitimate or fraudulent sample transaction, and run a prediction against the live AWS API.

## Highlights

- **Severe class imbalance handled deliberately:** only 0.17% of transactions are fraudulent, so the project uses stratified splitting, resampling inside the cross-validation pipeline, and metrics such as precision, recall, F1 and average precision rather than accuracy.
- **Hybrid resampling:** partial random undersampling to a 1:10 fraud-to-legitimate ratio, followed by SMOTE oversampling to a 1:1 ratio.
- **Threshold tuned, not assumed:** the decision threshold (approximately `0.1792`) was optimised using out-of-fold decision scores instead of relying on the default cut-off.
- **Clear improvement over the baseline:** holdout F1 rose from 0.4291 for the baseline SVC to 0.6961 for the final model, approximately a 62% relative improvement.
- **Serverless deployment:** a Lambda container image stored in private Amazon ECR, with 2,048 MB memory, a 30-second timeout and provisioned concurrency disabled.
- **Built-in usage protection:** an atomic DynamoDB counter enforces a hard limit of 5,000 requests per month, returning HTTP 429 once the limit is reached and failing closed with HTTP 503 if DynamoDB is unavailable.
- **Tested end to end:** 26 automated tests cover the endpoints, predictions, validation, model unavailability, routing, quota middleware and CORS.

## System architecture

The diagram below follows the project through three stages: developing the model, deploying it to AWS, and serving live predictions. The image is stored in [`architecture/system-architecture.png`](architecture/system-architecture.png), and the Mermaid source is stored in [`architecture/system-architecture.mmd`](architecture/system-architecture.mmd).

<div align="center">
  <img src="architecture/system-architecture.png" alt="System architecture diagram showing model development, AWS deployment and live inference" width="560">
</div>

1. **Model development:** the credit card transactions dataset is explored and prepared in [`notebooks/my-notebook.ipynb`](notebooks/my-notebook.ipynb). `Time` and `Amount` are scaled with `RobustScaler`, the training data is balanced using random undersampling followed by SMOTE, and a Support Vector Classifier is tuned with `GridSearchCV`. The decision threshold is then optimised using out-of-fold decision scores. The fitted pipeline is saved as `models/best_smote.joblib` and the threshold as `models/best_threshold.joblib`.
2. **AWS deployment:** the FastAPI application in `src/main.py` is adapted for Lambda by the Mangum handler in `src/lambda_handler.py`. `Dockerfile.lambda` packages the application with the saved model artefacts into a container image, which is pushed to a private Amazon ECR repository and deployed as the `credit-card-fraud-api` Lambda function in `eu-west-2`.
3. **Live inference:** the static frontend on GitHub Pages sends prediction requests to the public Lambda Function URL. The monthly quota middleware checks and increments an atomic counter in DynamoDB, allowing up to 5,000 requests per month. The transaction is then validated against the Pydantic schema, the model produces a decision score that is compared with the saved threshold, and the classification and decision score are returned to the browser.

## Model performance

The final model combines random undersampling, SMOTE oversampling, a Support Vector Classifier and decision threshold optimisation. It was evaluated on the original imbalanced 20% holdout set and compared with the baseline SVC.

| Metric | Baseline SVC | Final model |
|---|---:|---:|
| Precision | 0.3246 | 0.6698 |
| Recall | 0.6327 | 0.7245 |
| F1 score | 0.4291 | 0.6961 |
| Average precision | 0.4454 | 0.6654 |
| False positives | 129 | 35 |
| Fraudulent transactions detected | 62 | 71 |

The final model achieved approximately a **62% relative improvement in F1 score** over the baseline model, while cutting false positives from 129 to 35.

The final model correctly identified 71 of the 98 fraudulent transactions in the holdout set, missing the remaining 27. It also incorrectly flagged 35 legitimate transactions as fraudulent. This demonstrates the trade-off between fraud detection recall and false-positive reduction.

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
│   ├── system-architecture.mmd
│   └── system-architecture.png
├── data/
│   ├── processed/
│   └── raw/
├── docs/
│   ├── assets/
│   │   └── fraud-detection-demo.gif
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

## Getting started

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

## API reference

To run the API locally from the project root:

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

## AWS cloud deployment and web frontend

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
- The live API is unauthenticated (`AuthType: NONE`) so anyone can test it directly; monthly DynamoDB quota enforcement (`5,000` requests/month) protects against runaway model execution, though AWS Budgets notifications do not hard-cap invocations if traffic spikes past free-tier allowances.

## Project progress

The repository is complete. Phases 1–9 are complete, and the Phase 10 work on the README, architecture diagram, documentation and project demonstration is complete. The only item left in the progress tracker is adding the completed project to LinkedIn.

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
| 10. Portfolio and project finalisation | ✅ Repository complete; LinkedIn post remaining |

The [detailed project progress tracker](progress.md) lists every completed step.

## Project status

The AWS Lambda backend, with DynamoDB monthly quota protection, CloudWatch 7-day retention and CORS, is live, and the static web frontend in `docs/` is published on GitHub Pages.

## Licence

This project is released under the [MIT Licence](LICENSE).
