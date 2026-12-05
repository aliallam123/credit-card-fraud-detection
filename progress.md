
# project progress tracker

## phase 1: setup and data ingestion
- [x] initialise directory structure (data/raw, data/processed, notebooks, src)
- [x] configure requirements and gitignore to exclude large data files
- [x] load raw credit card transactions dataset
- [x] check shape, columns and data types
- [x] check for missing/null values (none found)

## phase 2: exploratory data analysis & preprocessing
- [x] analyse class imbalance (~99.83% legitimate vs ~0.17% fraud)
- [x] visualise transaction amount and time distributions
- [x] create stratified 80/20 train test split
- [x] configure RobustScaler for Amount and Time
- [x] create 50/50 balanced sub-sample for exploratory analysis only
- [x] create correlation heatmap and identify strongest negative correlations with fraud (V14, V12, V10)
- [x] investigate outliers using IQR (decided to retain them to preserve potential fraud signals)
- [x] build preprocessing and sampling pipeline to prevent data leakage
- [x] configure 3-fold stratified cross validation

## phase 3: baseline modelling & hyperparameter tuning
- [x] train baseline classifiers (Logistic Regression, KNN, SVC, Decision Tree)
- [x] evaluate initial models using F1, precision, recall and average precision
- [x] execute GridSearchCV hyperparameter tuning on all 4 models:
  - [x] Logistic Regression (CV F1: 0.1243)
  - [x] Decision Tree (CV F1: 0.1366)
  - [x] Support Vector Classifier (CV F1: 0.3854)
  - [x] K-Nearest Neighbours (CV F1: 0.1869)
- [x] extract best estimators
- [x] select SVC as the best baseline classifier
- [x] evaluate baseline SVC on holdout set (F1: 0.4291)

## phase 4: advanced resampling & model optimisation
- [x] configure partial random undersampling (1:10 fraud to legitimate ratio)
- [x] configure SMOTE oversampling to achieve a 1:1 ratio
- [x] build Hybrid SMOTE pipeline
- [x] compare random undersampling against Hybrid SMOTE using cross validation
- [x] improve CV F1 from 0.3854 to 0.6518
- [x] tune Hybrid SMOTE SVC hyperparameters using GridSearchCV
- [x] achieve tuned CV F1 of 0.6849 (C=0.1, polynomial kernel)
- [x] generate out-of-fold decision scores
- [x] optimise decision threshold (~0.1792)
- [x] achieve threshold-optimised validation F1 of 0.6947

## phase 5: final model evaluation
- [x] evaluate final model on original imbalanced 20% holdout dataset
- [x] calculate final performance metrics:
  - [x] Precision: 0.6698
  - [x] Recall: 0.7245
  - [x] F1: 0.6961
  - [x] Average Precision: 0.6654
- [x] generate confusion matrix (71 frauds detected, 27 missed, 35 false positives)
- [x] achieve approximately 62% relative improvement in test F1 over baseline
- [x] select Hybrid SMOTE + SVC as final model
- [x] document results and methodological limitations

## phase 6: model serialisation & notebook clean-up 
- [x] save trained pipeline using joblib
- [x] save optimised decision threshold
- [x] reload model and threshold
- [x] verify identical predictions after loading
- [x] consolidate library imports
- [x] remove unused libraries
- [x] remove redundant code and debugging cells
- [x] improve markdown documentation throughout notebook
- [x] fix Seaborn and Logistic Regression deprecation warnings
- [X] complete final code and comment review
- [X] restart kernel and run entire notebook
- [X] verify final results and check for remaining warnings
- [X] commit completed notebook to GitHub




## phase 7: FastAPI development (complete)
- [x] organise model artefacts and application directory
- [x] update notebook paths for relocated model artefacts
- [x] verify model and threshold load successfully from new directory
- [x] configure and install application dependencies
- [x] establish Git workflow using VS Code terminal
- [x] create Git workflow reference guide
- [x] understand FastAPI fundamentals
- [x] create FastAPI application (src/main.py)
- [x] build root GET endpoint
- [x] build basic health check endpoint (/health)
- [x] run local API server using Uvicorn
- [x] test basic endpoints and Swagger UI
- [x] commit and push application setup to GitHub
- [x] understand Pydantic fundamentals
- [x] create transaction schema (src/schemas.py)
- [x] define all 30 required numerical input features
- [x] implement transaction input validation using Pydantic
- [x] test valid inputs, missing fields and incorrect data types
- [x] load saved model and threshold into application
- [x] create POST /predict/ endpoint
- [x] convert incoming transaction into dictionary using model_dump()
- [x] convert dictionary into single-row Pandas DataFrame
- [x] verify DataFrame shape (1, 30)
- [x] commit and push transaction validation and model integration
- [x] verify input feature names and order match trained model schema
- [x] generate decision score using decision_function()
- [x] apply optimised decision threshold
- [x] return fraud prediction and decision score as JSON
- [x] remove temporary debugging print statements from prediction endpoint
- [x] test fraud predictions locally using Swagger UI
- [x] verify API predictions match notebook predictions for selected transactions
- [x] successfully test both prediction classes (0 and 1)
- [x] implement model readiness check (/ready)
- [x] implement HTTP 503 responses for model unavailability
- [x] implement model loading error handling using try/except
- [x] protect prediction endpoint against model unavailability
- [x] manually test model failure scenarios and recovery
- [x] implement stricter transaction input validation
- [x] enforce non-negative Time and Amount using Field(ge=0)
- [x] configure NaN and infinity rejection using ConfigDict
- [x] configure unexpected field rejection using extra="forbid"
- [x] install pytest and HTTP testing dependencies
- [x] understand pytest and FastAPI TestClient fundamentals
- [x] create automated testing file (tests/test_api.py)
- [x] create reusable sample transaction using dictionary comprehension
- [x] understand dictionary copying for independent tests
- [x] understand monkeypatch for temporary application state modification
- [x] identify correctly classified fraudulent transaction using decision_function()
- [x] create reusable fraudulent transaction dictionary
- [x] complete automated testing suite
- [x] test root endpoint
- [x] test health check endpoint
- [x] test model readiness endpoint
- [x] test legitimate prediction
- [x] test positive fraud prediction
- [x] test decision score against optimised threshold
- [x] test negative transaction amount rejection
- [x] test negative transaction time rejection
- [x] test missing feature rejection
- [x] test incorrect data type rejection
- [x] test unexpected field rejection
- [x] test negative PCA feature acceptance
- [x] test NaN rejection
- [x] test positive infinity rejection
- [x] test negative infinity rejection
- [x] test model readiness failure using monkeypatch
- [x] test prediction failure using monkeypatch
- [x] achieve 16/16 passing automated tests
- [x] identify installed dependency versions
- [x] resolve all 18 dependency compatibility warnings
- [x] resolve Starlette and HTTPX deprecation warning by installing HTTPX2
- [x] resolve Joblib and NumPy deprecation warnings by upgrading Joblib to 1.6.0
- [x] verify dependency compatibility using pip check
- [x] pin project dependency versions for reproducibility
- [x] verify matching Python and ML dependency versions across notebook and API environments
- [x] verify installation using pinned requirements.txt
- [x] remove temporary testing cells from notebook
- [x] simplify automated testing imports
- [x] remove redundant variable assignments
- [x] standardise Boolean assertions
- [x] organise automated tests into descriptive sections
- [x] complete final automated testing file review
- [x] run final automated testing suite
- [x] 16 tests passed
- [x] 0 tests failed
- [x] 0 warnings
- [x] 0 broken dependency requirements
- [x] execution time: 2.17 seconds
- [x] update README with completed API functionality and testing instructions
- [x] update project progress tracker
- [x] commit and push completed FastAPI application


## phase 8: Docker containerisation (next phase)
- [ ] understand Docker fundamentals
- [ ] understand the difference between Docker images and containers
- [ ] install and configure Docker Desktop
- [ ] verify Docker installation
- [ ] separate production dependencies from development and testing dependencies
- [ ] create Dockerfile
- [ ] select appropriate Python base image
- [ ] configure container working directory
- [ ] configure dependency installation
- [ ] copy application source code and model artefacts into image
- [ ] configure Uvicorn startup command
- [ ] configure application port
- [ ] configure .dockerignore
- [ ] build Docker image
- [ ] inspect Docker image size
- [ ] run container locally
- [ ] verify container logs
- [ ] test root endpoint inside container
- [ ] test health endpoint inside container
- [ ] test model readiness endpoint inside container
- [ ] test legitimate prediction inside container
- [ ] test fraudulent prediction inside container
- [ ] verify container predictions match local API predictions
- [ ] verify input validation inside container
- [ ] run automated tests in containerised environment
- [ ] verify reproducibility in a clean Linux environment
- [ ] review container security and optimise image size
- [ ] document Docker build and run commands
- [ ] update README and project progress tracker
- [ ] commit and push completed Docker configuration

## phase 9: AWS cloud deployment
- [ ] select appropriate AWS deployment service
- [ ] configure cloud infrastructure
- [ ] deploy containerised application
- [ ] test live prediction endpoint
- [ ] configure logging and monitoring
- [ ] implement basic API security

## phase 10: portfolio & project finalisation
- [ ] create comprehensive GitHub README
- [ ] create system architecture diagram
- [ ] document API usage and deployment instructions
- [ ] document model performance and limitations
- [ ] record project demonstration
- [ ] finalise GitHub repository
- [ ] add completed project to CV and LinkedIn
