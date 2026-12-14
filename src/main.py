
import os
import json
import logging
from datetime import datetime, timezone

import boto3
import joblib
import pandas as pd

from botocore.exceptions import ClientError
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from src.schemas import Transaction


app = FastAPI()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Monthly quota configuration
REQUEST_LIMIT = int(os.getenv("REQUEST_LIMIT", "5000"))
QUOTA_TABLE_NAME = os.getenv("QUOTA_TABLE_NAME")
QUOTA_CONTROLLER_FUNCTION = os.getenv("QUOTA_CONTROLLER_FUNCTION")

dynamodb = boto3.client("dynamodb")
lambda_client = boto3.client("lambda")


try:
    model = joblib.load("models/best_smote.joblib")
    threshold = joblib.load("models/best_threshold.joblib")

except Exception as e:
    model = None
    threshold = None
    logger.exception("Model loading failed: %s", e)


def trigger_quota_shutdown():
    """Ask the private controller to disable the public API."""
    if not QUOTA_CONTROLLER_FUNCTION:
        logger.error("Quota controller function ARN is not configured")
        return

    try:
        lambda_client.invoke(
            FunctionName=QUOTA_CONTROLLER_FUNCTION,
            InvocationType="Event",
            Payload=json.dumps({"action": "shutdown"}).encode("utf-8")
        )
    except Exception:
        logger.exception("Failed to trigger quota shutdown")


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
        response = dynamodb.update_item(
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
            },
            ReturnValues="UPDATED_NEW"
        )

        request_count = int(
            response["Attributes"]["request_count"]["N"]
        )

        if request_count >= REQUEST_LIMIT:
            trigger_quota_shutdown()

    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            trigger_quota_shutdown()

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


@app.post("/predict/")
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
