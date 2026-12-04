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

################################################################################################

def test_negative_amount():
    transaction = sample_transaction.copy()
    transaction["Amount"] = -1
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422
   

def test_negative_time():
    transaction = sample_transaction.copy()
    transaction["Time"] = -1
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422
    

def test_missing_feature():
    transaction = sample_transaction.copy()
    transaction.pop("V1")
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422
   

def test_invalid_type():
    transaction = sample_transaction.copy()
    transaction["Amount"] = "hello"
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422
   

def test_extra_field():
    transaction = sample_transaction.copy()
    transaction["Class"] = 1
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422
    