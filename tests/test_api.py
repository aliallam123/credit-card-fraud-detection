from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

sample_transaction = {f"V{x}": 0.0 for x in range(1, 29)}
sample_transaction["Time"] = 0.0
sample_transaction["Amount"] = 0.0

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Credit Card Fraud Detection API"}

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_ready():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"ready": True}


def test_predict():
    response = client.post("/predict/", json=sample_transaction)
    
    assert response.status_code == 200
    assert response.json()["prediction"] == 0
    assert response.json()["is_fraud"] is False