from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def valid_payload():
    return {
        "organization_name": "Northstar Commerce",
        "industry": "Retail",
        "team_size": "11-50",
        "currency": "EUR",
        "timezone": "Europe/Berlin",
        "data_sources": ["csv_excel", "shopify"],
        "growth_goals": ["repeat_purchases", "gross_margin"],
    }


def test_health_endpoint_is_live():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_discloses_preview_mode():
    response = client.get("/readyz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["mode"] == "preview"
    assert body["authentication"] == "not_configured"


def test_platform_metadata_does_not_claim_authentication():
    body = client.get("/api/v1/meta").json()
    assert body["authentication"] == "not_configured"
    assert body["workspace_persistence"] == "disabled"


def test_onboarding_preview_validates_and_does_not_persist():
    response = client.post("/api/v1/onboarding/preview", json=valid_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "preview"
    assert body["persistence"] == "disabled"
    assert body["setup_brief"]["currency"] == "EUR"
    assert "No account or workspace was created" in body["message"]


def test_onboarding_rejects_unknown_fields():
    payload = valid_payload()
    payload["is_admin"] = True
    response = client.post("/api/v1/onboarding/preview", json=payload)
    assert response.status_code == 422


def test_onboarding_rejects_invalid_currency():
    payload = valid_payload()
    payload["currency"] = "EURO"
    response = client.post("/api/v1/onboarding/preview", json=payload)
    assert response.status_code == 422


def test_onboarding_requires_at_least_one_growth_goal():
    payload = valid_payload()
    payload["growth_goals"] = []
    response = client.post("/api/v1/onboarding/preview", json=payload)
    assert response.status_code == 422
