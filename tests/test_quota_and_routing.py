from fastapi.testclient import TestClient
import src.main as main
from tests.test_api import fraudulent_transaction, sample_transaction

client = TestClient(main.app)


def test_predict_no_trailing_slash_no_redirect():
    response = client.post("/predict", json=sample_transaction, follow_redirects=False)
    assert response.status_code == 200
    assert response.json()["prediction"] == 0
    assert response.json()["is_fraud"] is False


def test_predict_trailing_slash_no_redirect():
    response = client.post("/predict/", json=fraudulent_transaction, follow_redirects=False)
    assert response.status_code == 200
    assert response.json()["prediction"] == 1
    assert response.json()["is_fraud"] is True


def test_openapi_preserves_predict_route():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/predict/" in paths
    assert "post" in paths["/predict/"]


def test_quota_shutdown_behaviour_removed():
    assert not hasattr(main, "lambda_client")
    assert not hasattr(main, "trigger_quota_shutdown")
    assert not hasattr(main, "QUOTA_CONTROLLER_FUNCTION")


def test_quota_middleware_enforces_atomic_5000_limit(monkeypatch):
    calls = []

    class FakeDynamoDB:
        def update_item(self, **kwargs):
            calls.append(kwargs)
            return {}

    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", "FraudDetectionMonthlyQuota")
    monkeypatch.setattr(main, "REQUEST_LIMIT", 5000)
    monkeypatch.setattr(main, "dynamodb", FakeDynamoDB())

    response = client.post("/predict", json=sample_transaction, follow_redirects=False)
    assert response.status_code == 200
    assert len(calls) == 1
    assert calls[0]["TableName"] == "FraudDetectionMonthlyQuota"
    assert calls[0]["UpdateExpression"] == "ADD request_count :inc"
    assert "request_count < :limit" in calls[0]["ConditionExpression"]
    assert calls[0]["ExpressionAttributeValues"][":limit"] == {"N": "5000"}


def test_quota_middleware_returns_429_when_limit_reached(monkeypatch):
    class LimitReachedDynamoDB:
        def update_item(self, **kwargs):
            raise main.ClientError(
                {"Error": {"Code": "ConditionalCheckFailedException"}},
                "UpdateItem",
            )

    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", "FraudDetectionMonthlyQuota")
    monkeypatch.setattr(main, "dynamodb", LimitReachedDynamoDB())

    response = client.post("/predict", json=sample_transaction, follow_redirects=False)
    assert response.status_code == 429
    assert response.json() == {"detail": "Monthly API request limit reached"}


def test_quota_middleware_fails_closed_on_dynamodb_error(monkeypatch):
    class FailingDynamoDB:
        def update_item(self, **kwargs):
            raise main.ClientError(
                {"Error": {"Code": "InternalServerError"}},
                "UpdateItem",
            )

    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", "FraudDetectionMonthlyQuota")
    monkeypatch.setattr(main, "dynamodb", FailingDynamoDB())

    response = client.post("/predict", json=sample_transaction, follow_redirects=False)
    assert response.status_code == 503
    assert response.json() == {"detail": "Unable to verify API quota"}


def test_quota_middleware_fails_closed_when_unconfigured_in_lambda(monkeypatch):
    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", None)
    monkeypatch.setenv("AWS_LAMBDA_FUNCTION_NAME", "credit-card-fraud-api")

    response = client.post("/predict", json=sample_transaction, follow_redirects=False)
    assert response.status_code == 503
    assert response.json() == {"detail": "Quota protection is not configured"}


def test_cors_preflight_skips_quota_and_allows_github_pages(monkeypatch):
    calls = []

    class FakeDynamoDB:
        def update_item(self, **kwargs):
            calls.append(kwargs)
            return {}

    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", "FraudDetectionMonthlyQuota")
    monkeypatch.setattr(main, "dynamodb", FakeDynamoDB())

    response = client.options(
        "/predict/",
        headers={
            "Origin": "https://aliallam123.github.io",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "https://aliallam123.github.io"
    assert calls == []


def test_cors_headers_present_on_429_and_localhost_blocked_for_untrusted_origin(monkeypatch):
    class LimitReachedDynamoDB:
        def update_item(self, **kwargs):
            raise main.ClientError(
                {"Error": {"Code": "ConditionalCheckFailedException"}},
                "UpdateItem",
            )

    monkeypatch.setattr(main, "QUOTA_TABLE_NAME", "FraudDetectionMonthlyQuota")
    monkeypatch.setattr(main, "dynamodb", LimitReachedDynamoDB())

    local_resp = client.post(
        "/predict/",
        json=sample_transaction,
        headers={"Origin": "http://127.0.0.1:5500"},
    )
    assert local_resp.status_code == 429
    assert local_resp.headers.get("access-control-allow-origin") == "http://127.0.0.1:5500"

    untrusted_resp = client.post(
        "/predict/",
        json=sample_transaction,
        headers={"Origin": "https://untrusted.example"},
    )
    assert untrusted_resp.status_code == 429
    assert "access-control-allow-origin" not in untrusted_resp.headers

