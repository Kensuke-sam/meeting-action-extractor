from __future__ import annotations

from fastapi.testclient import TestClient


def test_workflow(client: TestClient, auth_headers: dict[str, str]) -> None:
    payload = {
        "title": "Sprint planning",
        "organizer_email": "pm@example.com",
        "transcript": "Alice will update the onboarding copy by Friday. Bob will review the "
        "analytics dashboard next Tuesday.",
    }
    create_response = client.post(
        "/meetings",
        json=payload,
        headers=auth_headers,
    )
    assert create_response.status_code == 201

    record_id = create_response.json()["id"]
    analysis_response = client.post(
        f"/meetings/{record_id}/extract-actions",
        headers=auth_headers,
    )
    assert analysis_response.status_code == 200
    assert analysis_response.json()["follow_up_owner"] == "Alice"

    get_response = client.get(
        f"/meetings/{record_id}/analysis",
        headers=auth_headers,
    )
    assert get_response.status_code == 200
