from fastapi import FastAPI
from src.schemas import Transaction
import joblib
import pandas as pd

app = FastAPI()

model = joblib.load('models/best_smote.joblib')
threshold = joblib.load('models/best_threshold.joblib')


@app.post("/predict/")
async def predict(transaction: Transaction):
    transaction_dict = transaction.model_dump()
    df = pd.DataFrame([transaction_dict])
    print(df)
    print(df.shape)
    return transaction

@app.get("/")
async def root():
    return {"message": "Credit Card Fraud Detection API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}