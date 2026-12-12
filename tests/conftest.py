import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "test.db"))
    with TestClient(create_app()) as test_client:
        yield test_client


@pytest.fixture
def group_id(client):
    response = client.post(
        "/groups", json={"name": "Dinner", "participants": ["Dev", "Rhea", "Asha"]}
    )
    assert response.status_code == 201
    return response.json()["id"]
