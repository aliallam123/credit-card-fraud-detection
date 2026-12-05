from fastapi.testclient import TestClient
import src.main as main

client = TestClient(main.app)

sample_transaction = {f"V{x}": 0.0 for x in range(1, 29)}
sample_transaction["Time"] = 0.0
sample_transaction["Amount"] = 0.0

fraudulent_transaction = {
    "Time": 6986.0,
    "V1": -4.39797444171999,
    "V2": 1.35836702839758,
    "V3": -2.5928442182573,
    "V4": 2.67978696694832,
    "V5": -1.12813094208956,
    "V6": -1.70653638774951,
    "V7": -3.49619729302467,
    "V8": -0.248777743025673,
    "V9": -0.24776789948008,
    "V10": -4.80163740602813,
    "V11": 4.89584422347523,
    "V12": -10.9128193194019,
    "V13": 0.184371685834387,
    "V14": -6.77109672468083,
    "V15": -0.0073261825777121,
    "V16": -7.35808322132346,
    "V17": -12.5984185405511,
    "V18": -5.13154862842983,
    "V19": 0.308333945758691,
    "V20": -0.17160787864796,
    "V21": 0.573574068424352,
    "V22": 0.176967718048195,
    "V23": -0.436206883597401,
    "V24": -0.0535018648884285,
    "V25": 0.252405261951833,
    "V26": -0.657487754764504,
    "V27": -0.827135714578603,
    "V28": 0.849573379985768,
    "Amount": 59.0
}

################################################################################################
# Endpoint tests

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

################################################################################################
# Prediction tests

def test_predict():
    response = client.post("/predict/", json=sample_transaction)
    
    assert response.status_code == 200
    assert response.json()["prediction"] == 0
    assert response.json()["is_fraud"] is False

def test_fraud_prediction():
    response = client.post("/predict/", json=fraudulent_transaction)
    assert response.status_code == 200
    assert response.json()["decision_score"] >= main.threshold
    assert response.json()["prediction"] == 1
    assert response.json()["is_fraud"] is True

################################################################################################
# Input validation tests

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

def test_negative_pca():
    transaction = sample_transaction.copy()
    transaction["V1"] = -5.0
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 200

def test_nan():
    transaction = sample_transaction.copy()
    transaction["V1"] = "NaN"
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422

def test_positive_infinity():
    transaction = sample_transaction.copy()
    transaction["V1"] = "Infinity"
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422

def test_negative_infinity():
    transaction = sample_transaction.copy()
    transaction["V1"] = "-Infinity"
    response = client.post("/predict/", json=transaction)
    assert response.status_code == 422

################################################################################################
# Model unavailability tests

def test_ready_unavailable(monkeypatch):
    monkeypatch.setattr(main, "model", None)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Model not ready"}

def test_predict_unavailable(monkeypatch):
    monkeypatch.setattr(main, "model", None)
    response = client.post("/predict/", json=sample_transaction)
    assert response.status_code == 503
    assert response.json() == {"detail": "Model not ready"}

################################################################################################
    