"""E3 — Ticketen bilaketa: testak lehenago.

Testak `client` fixture-arekin daude idatzita (tests/conftest.py).
Bilaketa: `GET /tickets?q=...` tituluan eta deskribapenean, maiuskulak
eta minuskulak bereizi gabe, LIKE-ren komodinak literaltzat hartuta.
"""

import pytest


def test_bilaketa_tituluan_egiten_du(client):
    client.post("/tickets", json={"title": "Ordainketa ez da egiten"})
    client.post("/tickets", json={"title": "Saioa hasteko errorea"})

    response = client.get("/tickets?q=ordainketa")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_deskribapenean_ere_egiten_du(client):
    client.post(
        "/tickets",
        json={
            "title": "Erorea fakturazioan",
            "description": "BEZaren kalkulua okerra da.",
        },
    )
    client.post("/tickets", json={"title": "Beste gai bat"})

    response = client.get("/tickets", params={"q": "bezaren"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Erorea fakturazioan"]


def test_bilaketa_emaitzarik_gabea(client):
    client.post("/tickets", json={"title": "Ordainketa ez da egiten"})

    response = client.get("/tickets", params={"q": "arrastorik ez"})

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("q", ["", "   "])
def test_bilaketa_q_hutsa_dena_itzultzen_du(client, q):
    client.post("/tickets", json={"title": "Lehenengoa"})
    client.post("/tickets", json={"title": "Bigarrena"})

    response = client.get("/tickets", params={"q": q})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Lehenengoa", "Bigarrena"]


def test_bilaketa_zuriuneak_kentzen_ditu(client):
    client.post("/tickets", json={"title": "Ordainketa ez da egiten"})
    client.post("/tickets", json={"title": "Saioa hasteko errorea"})

    response = client.get("/tickets", params={"q": "   ordainketa  "})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_status_iragazkiarekin_konbinatzen_da(client):
    client.post("/tickets", json={"title": "Errorea ordainketan", "status": "open"})
    client.post("/tickets", json={"title": "Errorea fakturan", "status": "in_progress"})
    client.post("/tickets", json={"title": "Beste gai bat", "status": "open"})

    response = client.get("/tickets", params={"q": "errorea", "status": "open"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Errorea ordainketan"]


def test_bilaketa_portzentua_literala_da(client):
    client.post("/tickets", json={"title": "1000 ordainduta"})
    client.post("/tickets", json={"title": "100% kobratuta"})

    response = client.get("/tickets", params={"q": "100%"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["100% kobratuta"]


def test_bilaketa_azpimarra_literala_da(client):
    client.post("/tickets", json={"title": "ticketXa"})
    client.post("/tickets", json={"title": "ticket_a"})

    response = client.get("/tickets", params={"q": "ticket_a"})

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["ticket_a"]
