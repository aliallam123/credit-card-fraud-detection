# Project progress tracker

## Phase 1: setup and data ingestion
- [x] Initialise directory structure (`data/raw`, `data/processed`, `notebooks`, `src`)
- [x] Configure requirements and Git ignore rules to exclude large data files
- [x] Load raw credit card transactions dataset
- [x] Check shape, columns and data types
- [x] Check for missing/null values (none found)

## Phase 2: exploratory data analysis and preprocessing
- [x] Analyse class imbalance (~99.83% legitimate vs ~0.17% fraud)
- [x] Visualise transaction amount and time distributions
- [x] Create stratified 80/20 train/test split
- [x] Configure RobustScaler for Amount and Time
- [x] Create 50/50 balanced sub-sample for exploratory analysis only
- [x] Create correlation heatmap and identify strongest negative correlations with fraud (V14, V12, V10)
- [x] Investigate outliers using IQR and retain them to preserve potential fraud signals
- [x] Build preprocessing and sampling pipeline to prevent data leakage
- [x] Configure 3-fold stratified cross-validation

## Phase 3: baseline modelling and hyperparameter tuning
- [x] Train baseline classifiers (Logistic Regression, KNN, SVC, Decision Tree)
- [x] Evaluate initial models using F1, precision, recall and average precision
- [x] Execute GridSearchCV hyperparameter tuning on all four models:
  - [x] Logistic Regression (CV F1: 0.1243)
  - [x] Decision Tree (CV F1: 0.1366)
  - [x] Support Vector Classifier (CV F1: 0.3854)
  - [x] K-Nearest Neighbours (CV F1: 0.1869)
- [x] Extract best estimators
- [x] Select SVC as the best baseline classifier
- [x] Evaluate baseline SVC on holdout set (F1: 0.4291)

## Phase 4: advanced resampling and model optimisation
- [x] Configure partial random undersampling (1:10 fraud-to-legitimate ratio)
- [x] Configure SMOTE oversampling to achieve a 1:1 ratio
- [x] Build Hybrid SMOTE pipeline
- [x] Compare random undersampling against Hybrid SMOTE using cross-validation
- [x] Improve CV F1 from 0.3854 to 0.6518
- [x] Tune Hybrid SMOTE SVC hyperparameters using GridSearchCV
- [x] Achieve tuned CV F1 of 0.6849 (C=0.1, polynomial kernel)
- [x] Generate out-of-fold decision scores
- [x] Optimise decision threshold (~0.1792)
- [x] Achieve threshold-optimised validation F1 of 0.6947

## Phase 5: final model evaluation
- [x] Evaluate final model on original imbalanced 20% holdout dataset
- [x] Calculate final performance metrics:
  - [x] Precision: 0.6698
  - [x] Recall: 0.7245
  - [x] F1: 0.6961
  - [x] Average Precision: 0.6654
- [x] Generate confusion matrix (71 frauds detected, 27 missed, 35 false positives)
- [x] Achieve approximately 62% relative improvement in test F1 over baseline
- [x] Select Hybrid SMOTE + SVC as final model
- [x] Document results and methodological limitations

## Phase 6: model serialisation and notebook clean-up
- [x] Save trained pipeline using joblib
- [x] Save optimised decision threshold
- [x] Reload model and threshold
- [x] Verify identical predictions after loading
- [x] Consolidate library imports
- [x] Remove unused libraries
- [x] Remove redundant code and debugging cells
- [x] Improve markdown documentation throughout notebook
- [x] Fix Seaborn and Logistic Regression deprecation warnings
- [x] Complete final code and comment review
- [x] Restart kernel and run entire notebook
- [x] Verify final results and check for remaining warnings
- [x] Commit completed notebook to GitHub

## Phase 7: FastAPI development (complete)
- [x] Organise model artefacts and application directory
- [x] Update notebook paths for relocated model artefacts
- [x] Verify model and threshold load successfully from new directory
- [x] Configure and install application dependencies
- [x] Establish Git workflow using VS Code terminal
- [x] Create Git workflow reference guide
- [x] Understand FastAPI fundamentals
- [x] Create FastAPI application (`src/main.py`)
- [x] Build root GET endpoint
- [x] Build basic health check endpoint (`/health`)
- [x] Run local API server using Uvicorn
- [x] Test basic endpoints and Swagger UI
- [x] Commit and push application setup to GitHub
- [x] Understand Pydantic fundamentals
- [x] Create transaction schema (`src/schemas.py`)
- [x] Define all 30 required numerical input features
- [x] Implement transaction input validation using Pydantic
- [x] Test valid inputs, missing fields and incorrect data types
- [x] Load saved model and threshold into application
- [x] Create `POST /predict/` endpoint
- [x] Convert incoming transaction into dictionary using `model_dump()`
- [x] Convert dictionary into single-row Pandas DataFrame
- [x] Verify DataFrame shape (1, 30)
- [x] Commit and push transaction validation and model integration
- [x] Verify input feature names and order match trained model schema
- [x] Generate decision score using `decision_function()`
- [x] Apply optimised decision threshold
- [x] Return fraud prediction and decision score as JSON
- [x] Remove temporary debugging print statements from prediction endpoint
- [x] Test fraud predictions locally using Swagger UI
- [x] Verify API predictions match notebook predictions for selected transactions
- [x] Successfully test both prediction classes (0 and 1)
- [x] Implement model readiness check (`/ready`)
- [x] Implement HTTP 503 responses for model unavailability
- [x] Implement model loading error handling using try/except
- [x] Protect prediction endpoint against model unavailability
- [x] Manually test model failure scenarios and recovery
- [x] Implement stricter transaction input validation
- [x] Enforce non-negative Time and Amount using `Field(ge=0)`
- [x] Configure NaN and infinity rejection using `ConfigDict`
- [x] Configure unexpected field rejection using `extra="forbid"`
- [x] Install pytest and HTTP testing dependencies
- [x] Understand pytest and FastAPI TestClient fundamentals
- [x] Create automated testing file (`tests/test_api.py`)
- [x] Create reusable sample transaction using dictionary comprehension
- [x] Understand dictionary copying for independent tests
- [x] Understand monkeypatch for temporary application state modification
- [x] Identify correctly classified fraudulent transaction using `decision_function()`
- [x] Create reusable fraudulent transaction dictionary
- [x] Complete automated testing suite
- [x] Test root, health and readiness endpoints
- [x] Test legitimate and fraudulent predictions
- [x] Test decision score against optimised threshold
- [x] Test negative transaction amount and time rejection
- [x] Test missing feature rejection
- [x] Test incorrect data type rejection
- [x] Test unexpected field rejection
- [x] Test negative PCA feature acceptance
- [x] Test NaN rejection
- [x] Test positive and negative infinity rejection
- [x] Test model readiness failure using monkeypatch
- [x] Test prediction failure using monkeypatch
- [x] Achieve 16/16 passing automated tests
- [x] Identify installed dependency versions
- [x] Resolve dependency compatibility warnings
- [x] Resolve Starlette and HTTPX deprecation warning by installing HTTPX2
- [x] Resolve Joblib and NumPy deprecation warnings by upgrading Joblib to 1.6.0
- [x] Verify dependency compatibility using `pip check`
- [x] Pin project dependency versions for reproducibility
- [x] Verify matching Python and ML dependency versions across notebook and API environments
- [x] Verify installation using pinned `requirements.txt`
- [x] Remove temporary testing cells from notebook
- [x] Simplify automated testing imports
- [x] Remove redundant variable assignments
- [x] Standardise Boolean assertions
- [x] Organise automated tests into descriptive sections
- [x] Complete final automated testing file review
- [x] Run final automated testing suite: 16 passed, 0 failed, 0 warnings locally
- [x] Verify no broken dependency requirements
- [x] Update README with completed API functionality and testing instructions
- [x] Update project progress tracker
- [x] Commit and push completed FastAPI application

## Phase 8: Docker containerisation (complete)
- [x] Understand Docker fundamentals
- [x] Understand the difference between Docker images and containers
- [x] Install and configure Docker Desktop
- [x] Verify Docker installation and run `hello-world`
- [x] Separate production dependencies from development and testing dependencies
- [x] Create `Dockerfile`
- [x] Select Python 3.13 slim base image
- [x] Configure container working directory
- [x] Configure dependency installation from `requirements-api.txt`
- [x] Copy application source code and model artefacts into image
- [x] Configure Uvicorn startup command
- [x] Configure application port 8000
- [x] Configure `.dockerignore`
- [x] Build Docker image successfully
- [x] Inspect Docker image size and layer history
- [x] Run container locally and map host port 8000 to container port 8000
- [x] Verify container logs and Uvicorn startup
- [x] Test root endpoint inside container
- [x] Test health endpoint inside container
- [x] Test model readiness endpoint inside container
- [x] Test legitimate prediction inside container
- [x] Test fraudulent prediction inside container
- [x] Verify container predictions match local API predictions
- [x] Verify input validation inside container (negative Amount returns HTTP 422)
- [x] Run automated tests in a containerised Linux environment (16 passed)
- [x] Verify application execution and automated tests inside Docker's Linux environment
- [x] Configure the production container to run as non-root user `app` (UID 100)
- [x] Rebuild image and verify the non-root runtime user
- [x] Re-run all 16 automated tests against the updated image
- [x] Review Docker image layers and assess image-size optimisation opportunities
- [x] Document Docker build, run, inspection and test commands in README
- [x] Update README and project progress tracker
- [x] Commit and push final Docker hardening and documentation changes

**Phase 8 notes**
- The Docker image was reported by Docker as 664 MB local disk usage and 152 MB content size. These are different Docker storage measurements.
- The largest application layer is the 378 MB Python dependency installation layer, primarily due to the scientific Python and machine learning stack.
- Further image-size optimisation has been reviewed but not applied. No dependencies have been removed because they are required by the application/model environment.
- The application and automated tests have been exercised inside Docker's Linux environment. A separate physical machine or CI runner has not yet been used.
- The Docker test run passed 16/16 tests. It emitted one upstream OpenTelemetry deprecation warning from FastAPI telemetry; this did not cause a test failure.

## Phase 9: AWS cloud deployment (complete)

The deployed API, monthly quota protection and GitHub Pages frontend are complete for this project. Optional follow-up checks that were not carried out are listed under [Post-deployment checklist](#post-deployment-checklist-optional). They are not marked as done.

- [x] Select appropriate AWS deployment service
  - [x] Use AWS Lambda with a public Lambda Function URL.
  - [x] Store the container image in a private Amazon ECR repository.
  - [x] Deploy in the London region (`eu-west-2`).
  - [x] Use the AWS Python 3.13 Lambda container base image.
  - [x] Use Mangum to adapt the existing FastAPI application to Lambda. Verify implementation.
  - [x] Do not use ECS, Fargate, EC2, Lightsail or API Gateway.
  - [x] Verify AWS Free Tier eligibility and avoid fixed monthly infrastructure costs (Lambda Always Free, DynamoDB switched to `PROVISIONED` 5 RCU/5 WCU Always Free, 7-day CloudWatch retention; private ECR free tier is 500 MB for 12 months).

- [x] Configure cloud infrastructure
  - [x] Check AWS account status, billing settings and Free Tier eligibility (requires AWS Billing Console).
  - [x] Review Free Tier usage for Lambda, DynamoDB, KMS and CloudWatch.
  - [x] Confirm displayed Free Tier usage is within the applicable allowances.
  - [x] Access AWS Billing Console and review current account cost summary.
  - [x] Confirm current month-to-date AWS spend ($0.02 as of 19 December 2026).
  - [x] Install and configure AWS CLI.
  - [x] Configure the AWS region as `eu-west-2`.
  - [x] Create a private ECR repository.
  - [x] Create a separate `Dockerfile.lambda` while preserving the existing Dockerfile for local deployment.
  - [x] Create `requirements-lambda.txt`.
  - [x] Verify the pinned Mangum dependency (`mangum==0.22.0`).
  - [x] Build the Lambda container image for `x86_64`.
  - [x] Push the image to ECR.
  - [x] Create the Lambda function using the ECR image.
  - [x] Configure Lambda memory to 2,048 MB.
  - [x] Configure Lambda timeout to 30 seconds.
  - [x] Review account concurrency limits (account max is 10 concurrent executions; removed reserved-concurrency shutdown/reset dependency).
  - [x] Keep provisioned concurrency disabled.
  - [x] Create a public Lambda Function URL with authentication type `NONE`.
  - [x] Configure public Function URL invocation permissions.
  - [x] Configure IAM permissions for the API and quota controller.

- [x] Deploy containerised application
  - [x] Test the Lambda container locally before deployment.
  - [x] Deploy the application using the ECR container image.
  - [x] Confirm the Lambda function starts successfully.
  - [x] Confirm the existing FastAPI application works through the Mangum adapter (fixed `/predict` and `/predict/` routing to eliminate Lambda Function URL `307` redirects).
  - [x] Verify that the trained model files are included and load correctly.
  - [x] Confirm the public Function URL is accessible.

- [x] Test live prediction endpoint
  - [x] Test `/`, `/docs` and `/openapi.json`.
  - [x] Test `/health`.
  - [x] Test `/ready`.
  - [x] Submit a legitimate transaction to `/predict` and `/predict/` (HTTP 200 without redirects).
  - [x] Submit a known fraudulent transaction to `/predict` and `/predict/` (HTTP 200 without redirects).
  - [x] Confirm live predictions match the existing local API.
  - [x] Test invalid inputs, missing features, NaN, infinity, extra fields and malformed JSON live (HTTP 422).
  - [x] Measure cold-start (~8.6 s) and normal request times (~44–86 ms GETs; ~70–344 ms POSTs).
  - [x] Test simultaneous requests (5 concurrent `POST /predict/` calls succeeded with HTTP 200).

- [x] Configure logging and monitoring
  - [x] Enable CloudWatch logging.
  - [x] Set log retention to 7 days.
  - [x] Avoid logging transaction payloads or sensitive information.
  - [x] Create a $1 Zero-Spend Budget in AWS Billing Console.
  - [x] Create a $5 monthly cost budget in AWS Billing Console.
  - [x] Configure $5 budget alerts at 80% and 100% of actual spend, and 100% of forecasted spend.
  - [x] Avoid expensive monitoring features such as Container Insights.

- [x] Implement basic API security
  - [x] Keep the public API accessible without authentication so recruiters can test it.
  - [x] Retain existing strict Pydantic input validation.
  - [x] Restrict IAM permissions to the resources required by the API and controller.
  - [x] Keep the quota controller private and inaccessible through a public URL.
  - [x] Verify that stack traces, credentials and internal infrastructure details are not exposed.
  - [x] Configure CORS for GitHub Pages and localhost development (outermost `CORSMiddleware`, skipping quota checks on `OPTIONS` preflight).
  - [x] Implement monthly API usage tracking and protection in the API middleware.

- [x] Implement automatic monthly usage protection
  - [x] Set a hard monthly limit of **5,000 total public API requests** in configuration.
  - [x] Count requests to all public endpoints through the HTTP middleware.
  - [x] Create a DynamoDB table to track monthly request usage (`PROVISIONED` 5 RCU / 5 WCU within Always Free tier).
  - [x] Use a UTC month key (`YYYY-MM`) so each month has a separate counter.
  - [x] Implement an atomic conditional DynamoDB update.
  - [x] Reject requests once the monthly limit has been reached in the middleware (HTTP `429`).
  - [x] Ensure requests exceeding the limit cannot execute the fraud detection model through the middleware.
  - [x] If DynamoDB is unavailable, fail closed and do not process predictions (HTTP `503`).
  - [x] Remove unnecessary Lambda concurrency shutdown calls from the API middleware (replaced by atomic DynamoDB `HTTP 429` enforcement and automatic monthly `YYYY-MM` rollover).
  - [x] Use the new UTC month key for the fresh 5,000-request allowance.

- [x] Test automatic usage protection before making the API public
  - [x] Verify atomic 5,000-request cap, HTTP `429`, and fail-closed `503` behaviour in automated tests (`tests/test_quota_and_routing.py`).

- [x] Monitor AWS costs and free-tier usage
  - [x] Account for the Lambda free allowance of 1 million requests and 400,000 GB-seconds per month.
  - [x] At 2 GB memory and a 30-second timeout, account for a maximum of 300,000 GB-seconds across 5,000 requests.
  - [x] Keep provisioned concurrency disabled.
  - [x] Keep the API's monthly request limit at 5,000.
  - [x] Create AWS cost budgets to monitor unexpected expenditure.
  - [x] Remember that AWS Budget alerts are notifications, not guaranteed spending caps.

- [x] Update documentation and finalise deployment
  - [x] Add the live API URL to the GitHub README.
  - [x] Document the AWS architecture and deployment process.
  - [x] Document the 5,000-request monthly limit and automatic reset.
  - [x] Include example API requests and responses.
  - [x] Ensure no AWS credentials or secrets are committed to GitHub.
  - [x] Perform a final end-to-end test using the public URL.
  - [x] Confirm the API is publicly accessible and monthly quota protection works as documented.

- [x] Build frontend application
  - [x] Inspect the existing repository and choose the frontend approach (zero-build static HTML/CSS/JS in `docs/` for GitHub Pages).
  - [x] Build a transaction input interface.
  - [x] Connect the frontend to the AWS prediction API.
  - [x] Display fraud classification and decision score.
  - [x] Implement loading, validation and error states.
  - [x] Enable GitHub Pages in repository settings (`main` branch `/docs` folder) to publish live URL.
  - [x] Test the complete frontend-to-AWS prediction journey in browser after enabling GitHub Pages.

## Phase 10: portfolio and project finalisation
- [ ] Create comprehensive final GitHub README after deployment
- [ ] Create system architecture diagram
- [ ] Document API usage and deployment instructions
- [ ] Document model performance and limitations
- [ ] Record project demonstration
- [ ] Finalise GitHub repository
- [ ] Add completed project to CV and LinkedIn

## Post-deployment checklist (optional)

These checks are outside the completed project phases. They have not been carried out and are not required to finish Phase 9.

- [ ] Verify excess concurrent requests (>10 account limit) are throttled rather than causing uncontrolled scaling.
- [ ] Monitor Lambda invocations, duration, errors, throttles and concurrency in AWS Console.
- [ ] Verify email notification delivery for both budgets.
- [ ] Prune old untagged ECR images in AWS Console and monitor DynamoDB usage.
- [ ] Optionally run a live smoke test with a temporary `REQUEST_LIMIT=5`.
- [ ] Monitor DynamoDB, ECR and CloudWatch charges separately in AWS Billing Console.
- [ ] Ensure no unnecessary AWS resources are left running.
