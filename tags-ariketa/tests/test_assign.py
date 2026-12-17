"""POST /tickets/{ticket_id}/assign endpoint berriaren probak."""


def ticket_payload(**overrides):
    data = {
        "title": "Esleipenaren proba",
        "description": "Esleipen-endpointaren proba sintetikoa.",
        "status": "open",
        "priority": "medium",
        "assignee": None,
    }
    data.update(overrides)
    return data


def test_assign_ticket(client):
    ticket_id = client.post("/tickets", json=ticket_payload()).json()["id"]

    response = client.post(f"/tickets/{ticket_id}/assign", json={"assignee": "  ane  "})

    assert response.status_code == 200
    assert response.json()["assignee"] == "ane"
    assert client.get(f"/tickets/{ticket_id}").json()["assignee"] == "ane"


def test_assign_ticket_blank_or_null_unassigns(client):
    ticket_id = client.post("/tickets", json=ticket_payload(assignee="ane")).json()["id"]

    response = client.post(f"/tickets/{ticket_id}/assign", json={"assignee": "   "})
    assert response.status_code == 200
    assert response.json()["assignee"] is None

    response = client.post(f"/tickets/{ticket_id}/assign", json={"assignee": None})
    assert response.status_code == 200
    assert response.json()["assignee"] is None


def test_assign_ticket_not_found(client):
    response = client.post("/tickets/9999/assign", json={"assignee": "ane"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket ez da aurkitu"


def test_assign_ticket_validation_errors(client):
    ticket_id = client.post("/tickets", json=ticket_payload()).json()["id"]

    # assignee derrigorrezkoa da.
    assert client.post(f"/tickets/{ticket_id}/assign", json={}).status_code == 422
    # Gehienezko luzera gaindituta.
    response = client.post(
        f"/tickets/{ticket_id}/assign", json={"assignee": "x" * 81}
    )
    assert response.status_code == 422
    # ticket_id baliogabea.
    assert client.post("/tickets/0/assign", json={"assignee": "ane"}).status_code == 422
    assert client.post("/tickets/abc/assign", json={"assignee": "ane"}).status_code == 422
