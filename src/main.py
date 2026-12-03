from fastapi import FastAPI, HTTPException
from src.schemas import Transaction
import joblib
import pandas as pd

app = FastAPI()

try:
    model = joblib.load('models/best_smote.joblib')
    threshold = joblib.load('models/best_threshold.joblib')

except Exception as e:
    model = None
    threshold = None
    print(e)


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

    return {"prediction": prediction,
            "is_fraud": prediction == 1,
            "decision_score": float(score[0])
            }

@app.get("/")
async def root():
    return {"message": "Credit Card Fraud Detection API"}

# purpose: Is the application running?
@app.get("/health")
async def health():
    return {"status": "healthy"}

# purpose: 	Is the application ready to make predictions?
@app.get("/ready")
async def ready():
    if model is not None and threshold is not None:
        ready = True
    else:
        raise HTTPException(status_code=503, detail="Model not ready")

    return {"ready": ready}
