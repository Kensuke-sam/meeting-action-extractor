from __future__ import annotations

from fastapi.testclient import TestClient


def test_healthz(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_protected_route_requires_api_key(client: TestClient) -> None:
    payload = {
        "title": "Sprint planning",
        "organizer_email": "pm@example.com",
        "transcript": "Alice will update the onboarding copy by Friday. Bob will review the "
        "analytics dashboard next Tuesday.",
    }
    response = client.post("/meetings", json=payload)
    assert response.status_code == 401
