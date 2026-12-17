"""Etiketen (tags) probak: sorrera, normalizazioa, balidazioa, iragazketa eta PATCH."""

import pytest


def ticket_payload(**overrides):
    data = {
        "title": "APIak 500 ematen du",
        "description": "Errorea ordainketa egitean",
        "status": "open",
        "priority": "urgent",
        "assignee": "ane",
    }
    data.update(overrides)
    return data


def test_create_ticket_without_tags_defaults_to_empty_list(client):
    response = client.post("/tickets", json=ticket_payload())

    assert response.status_code == 201
    assert response.json()["tags"] == []


def test_create_ticket_with_tags(client):
    response = client.post(
        "/tickets", json=ticket_payload(tags=["bug", "ordainketa"])
    )

    assert response.status_code == 201
    created = response.json()
    assert created["tags"] == ["bug", "ordainketa"]

    fetched = client.get(f"/tickets/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["tags"] == ["bug", "ordainketa"]


def test_tags_are_normalized(client):
    response = client.post(
        "/tickets", json=ticket_payload(tags=["BUG", " bug ", "Ordainketa"])
    )

    assert response.status_code == 201
    assert response.json()["tags"] == ["bug", "ordainketa"]


def test_duplicate_tags_are_removed(client):
    response = client.post(
        "/tickets", json=ticket_payload(tags=["bug", "BUG", " bug "])
    )

    assert response.status_code == 201
    assert response.json()["tags"] == ["bug"]


@pytest.mark.parametrize(
    "tags",
    [
        ["a", "b", "c", "d", "e", "f"],
        [""],
        ["   "],
        ["x" * 31],
    ],
)
def test_invalid_tags_are_rejected(client, tags):
    response = client.post("/tickets", json=ticket_payload(tags=tags))

    assert response.status_code == 422


def test_tag_length_limit_is_inclusive(client):
    response = client.post("/tickets", json=ticket_payload(tags=["x" * 30]))

    assert response.status_code == 201
    assert response.json()["tags"] == ["x" * 30]


def test_filter_by_tag(client):
    client.post("/tickets", json=ticket_payload(title="Bug ticket", tags=["BUG"]))
    client.post("/tickets", json=ticket_payload(title="Beste bat", tags=["ui"]))

    response = client.get("/tickets?tag=bug")

    assert response.status_code == 200
    assert [ticket["title"] for ticket in response.json()] == ["Bug ticket"]


def test_filter_by_tag_is_normalized(client):
    client.post("/tickets", json=ticket_payload(title="Bug ticket", tags=["bug"]))

    response = client.get("/tickets?tag= BUG ")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_combine_tag_with_status_and_priority_filters(client):
    client.post(
        "/tickets",
        json=ticket_payload(
            title="Open urgent bug", status="open", priority="urgent", tags=["bug"]
        ),
    )
    client.post(
        "/tickets",
        json=ticket_payload(
            title="Closed urgent bug",
            status="closed",
            priority="urgent",
            tags=["bug"],
        ),
    )
    client.post(
        "/tickets",
        json=ticket_payload(
            title="Open low bug", status="open", priority="low", tags=["bug"]
        ),
    )

    response = client.get("/tickets?tag=bug&status=open&priority=urgent")

    assert response.status_code == 200
    assert [ticket["title"] for ticket in response.json()] == ["Open urgent bug"]


def test_filter_by_unknown_tag_returns_empty_list(client):
    client.post("/tickets", json=ticket_payload(tags=["bug"]))

    response = client.get("/tickets?tag=ezdago")

    assert response.status_code == 200
    assert response.json() == []


def test_patch_replaces_tags(client):
    ticket_id = client.post(
        "/tickets", json=ticket_payload(tags=["bug", "ordainketa"])
    ).json()["id"]

    response = client.patch(
        f"/tickets/{ticket_id}", json={"tags": ["UI", " bug "]}
    )

    assert response.status_code == 200
    assert response.json()["tags"] == ["ui", "bug"]


def test_patch_without_tags_keeps_existing_tags(client):
    ticket_id = client.post(
        "/tickets", json=ticket_payload(tags=["bug"])
    ).json()["id"]

    response = client.patch(f"/tickets/{ticket_id}", json={"title": "Titulu berria"})

    assert response.status_code == 200
    assert response.json()["title"] == "Titulu berria"
    assert response.json()["tags"] == ["bug"]


def test_patch_tags_validation_errors(client):
    ticket_id = client.post(
        "/tickets", json=ticket_payload(tags=["bug"])
    ).json()["id"]

    too_many = client.patch(
        f"/tickets/{ticket_id}", json={"tags": ["a", "b", "c", "d", "e", "f"]}
    )
    assert too_many.status_code == 422

    null_tags = client.patch(f"/tickets/{ticket_id}", json={"tags": None})
    assert null_tags.status_code == 422
