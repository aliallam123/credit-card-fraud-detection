
import os
import logging
from datetime import datetime, timezone

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.schemas import Transaction

try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError:
    boto3 = None

    class ClientError(Exception):
        """Fallback when botocore is unavailable outside AWS Lambda."""

        def __init__(self, error_response, operation_name):
            self.response = error_response
            self.operation_name = operation_name
            super().__init__(str(error_response))


app = FastAPI()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Monthly quota configuration
REQUEST_LIMIT = int(os.getenv("REQUEST_LIMIT", "5000"))
QUOTA_TABLE_NAME = os.getenv("QUOTA_TABLE_NAME")

dynamodb = None


def get_dynamodb_client():
    """Lazily create and cache the DynamoDB client when quota enforcement is enabled."""
    global dynamodb
    if dynamodb is None:
        if boto3 is None:
            raise RuntimeError("boto3 is required when QUOTA_TABLE_NAME is configured")
        dynamodb = boto3.client("dynamodb")
    return dynamodb


try:
    model = joblib.load("models/best_smote.joblib")
    threshold = joblib.load("models/best_threshold.joblib")

except Exception as e:
    model = None
    threshold = None
    logger.exception("Model loading failed: %s", e)


@app.middleware("http")
async def monthly_quota_middleware(request: Request, call_next):
    # Local development bypass. AWS Lambda must have quota configured.
    if not QUOTA_TABLE_NAME:
        if os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
            return JSONResponse(
                status_code=503,
                content={"detail": "Quota protection is not configured"}
            )
        return await call_next(request)

    month = datetime.now(timezone.utc).strftime("%Y-%m")

    try:
        get_dynamodb_client().update_item(
            TableName=QUOTA_TABLE_NAME,
            Key={
                "month": {"S": month}
            },
            UpdateExpression="ADD request_count :inc",
            ConditionExpression=(
                "attribute_not_exists(request_count) "
                "OR request_count < :limit"
            ),
            ExpressionAttributeValues={
                ":inc": {"N": "1"},
                ":limit": {"N": str(REQUEST_LIMIT)}
            }
        )

    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Monthly API request limit reached"
                }
            )

        logger.exception("DynamoDB quota check failed")

        return JSONResponse(
            status_code=503,
            content={"detail": "Unable to verify API quota"}
        )

    except Exception:
        logger.exception("Unexpected quota middleware error")

        return JSONResponse(
            status_code=503,
            content={"detail": "Unable to verify API quota"}
        )

    return await call_next(request)


# Register after monthly_quota_middleware so CORS is outermost: preflight OPTIONS
# skips DynamoDB quota counting and 429/503 responses still carry CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://aliallam123.github.io"],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.post("/predict/")
@app.post("/predict", include_in_schema=False)
async def predict(transaction: Transaction):
    if model is None or threshold is None:
        raise HTTPException(status_code=503, detail="Model not ready")

    transaction_dict = transaction.model_dump()
    df = pd.DataFrame([transaction_dict])
    score = model.decision_function(df)

    if score[0] >= threshold:
        prediction = 1
    else:
        prediction = 0

    return {
        "prediction": prediction,
        "is_fraud": prediction == 1,
        "decision_score": float(score[0])
    }


@app.get("/")
async def root():
    return {"message": "Credit Card Fraud Detection API"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/ready")
async def ready():
    if model is not None and threshold is not None:
        return {"ready": True}

    raise HTTPException(status_code=503, detail="Model not ready")
