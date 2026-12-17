"""GET /tickets/stats endpoint berriaren probak."""


def ticket_payload(**overrides):
    data = {
        "title": "Estatistiken proba",
        "description": "Endpoint berriaren proba sintetikoa.",
        "status": "open",
        "priority": "medium",
        "assignee": "ane",
    }
    data.update(overrides)
    return data


def test_ticket_stats_empty_database(client):
    response = client.get("/tickets/stats")

    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "by_status": {"open": 0, "in_progress": 0, "blocked": 0, "closed": 0},
        "by_priority": {"low": 0, "medium": 0, "high": 0, "urgent": 0},
    }


def test_ticket_stats_counts_by_status_and_priority(client):
    client.post(
        "/tickets", json=ticket_payload(title="Open high", status="open", priority="high")
    )
    client.post(
        "/tickets", json=ticket_payload(title="Open high 2", status="open", priority="high")
    )
    client.post(
        "/tickets", json=ticket_payload(title="Closed low", status="closed", priority="low")
    )

    response = client.get("/tickets/stats")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert data["by_status"]["open"] == 2
    assert data["by_status"]["closed"] == 1
    assert data["by_status"]["in_progress"] == 0
    assert data["by_status"]["blocked"] == 0
    assert data["by_priority"]["high"] == 2
    assert data["by_priority"]["low"] == 1
    assert data["by_priority"]["medium"] == 0
    assert data["by_priority"]["urgent"] == 0


def test_ticket_stats_route_not_shadowed_by_ticket_id(client):
    """/tickets/stats bide finkoak ez du /tickets/{ticket_id} harrapatu behar."""

    response = client.get("/tickets/stats")

    assert response.status_code == 200
    assert "total" in response.json()
