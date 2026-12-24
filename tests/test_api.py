
import uuid

import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "offline" 


def test_valid_event(client):
    response = client.post("/events", json={
        "event_id": f"test-{uuid.uuid4()}",
        "temperature": 28.5,
        "humidity": 65
    })

    assert response.status_code == 201
    assert response.json["message"] == "Evento armazenado com sucesso"


def test_invalid_temperature(client):
    response = client.post("/events", json={
        "event_id": f"test-{uuid.uuid4()}",
        "temperature": 150,
        "humidity": 65
    })

    assert response.status_code == 400


def test_duplicate_event(client):
    event = {
        "event_id": f"test-{uuid.uuid4()}",
        "temperature": 28,
        "humidity": 60
    }

    first_response = client.post("/events", json=event)
    second_response = client.post("/events", json=event)

    assert first_response.status_code == 201
    assert second_response.status_code == 200
    assert second_response.json["message"] == "Evento duplicado ignorado"
