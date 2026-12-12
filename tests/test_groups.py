def test_creates_a_group(client):
    response = client.post(
        "/groups", json={"name": "Friday dinner", "participants": ["Dev", "Rhea", "Asha"]}
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Friday dinner"
