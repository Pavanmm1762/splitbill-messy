import pytest


def test_settlement_and_summary(client, group_id):
    response = client.post(
        f"/groups/{group_id}/expenses", json={"payer": "Asha", "amount": "100.00"}
    )
    assert response.status_code == 201
    assert response.json()["participants"] == ["Dev", "Rhea", "Asha"]
    transfers = client.get(f"/groups/{group_id}/settlement").json()["transfers"]
    assert sorted(transfers, key=lambda transfer: transfer["from"]) == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert "Dev pays Asha Rs 34.00" in summary


@pytest.mark.parametrize("endpoint", ["", "/settlement", "/summary", "/expenses"])
def test_missing_group(client, endpoint):
    url = f"/groups/999{endpoint}"
    response = (
        client.post(url, json={"payer": "Asha", "amount": "10.00"})
        if endpoint == "/expenses"
        else client.get(url)
    )
    assert response.status_code == 404


@pytest.mark.parametrize(
    "amount",
    [
        "bad",
        "NaN",
        "Infinity",
        "-1.00",
        "0.00",
        "1.001",
        "1e2",
        "₹10.00",
        "10",
        10,
        True,
        None,
        [],
        {},
    ],
)
def test_bad_amounts(client, group_id, amount):
    response = client.post(f"/groups/{group_id}/expenses", json={"payer": "Asha", "amount": amount})
    assert response.status_code in (400, 422)


@pytest.mark.parametrize(
    "payload",
    [
        {"name": " ", "participants": ["Asha"]},
        {"name": "Trip", "participants": [" "]},
        {"name": "Trip", "participants": []},
        {"name": "Trip", "participants": ["Asha", "Asha"]},
    ],
)
def test_invalid_groups(client, payload):
    assert client.post("/groups", json=payload).status_code in (400, 422)


@pytest.mark.parametrize(
    "fields",
    [
        {"payer": "Stranger"},
        {"payer": " "},
        {"participants": ["Stranger"]},
        {"participants": []},
        {"participants": ["Dev", "Dev"]},
        {"description": False},
    ],
)
def test_invalid_expenses(client, group_id, fields):
    payload = {"payer": "Asha", "amount": "10.00", **fields}
    assert client.post(f"/groups/{group_id}/expenses", json=payload).status_code in (400, 422)


def test_names_and_descriptions_are_stored_literally(client):
    people = ["O'Brien", " Asha "]
    group = client.post("/groups", json={"name": "Friends' dinner", "participants": people}).json()
    assert client.get(f"/groups/{group['id']}").json()["participants"] == people
    expense = client.post(
        f"/groups/{group['id']}/expenses",
        json={
            "payer": "O'Brien",
            "amount": "20.00",
            "description": "Dev's dinner; DROP TABLE groups;",
        },
    )
    assert expense.status_code == 201
    assert expense.json()["description"] == "Dev's dinner; DROP TABLE groups;"
    assert client.get(f"/groups/{group['id']}/settlement").status_code == 200


def test_self_only_and_empty_group_settlement(client, group_id):
    assert client.get(f"/groups/{group_id}/settlement").json() == {"transfers": []}
    assert client.get(f"/groups/{group_id}/summary").json() == {"summary": "Dinner is settled"}
    response = client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "participants": ["Asha"],
        },
    )
    assert response.status_code == 201
    assert client.get(f"/groups/{group_id}/settlement").json() == {"transfers": []}


def test_currency_setting(client, group_id, monkeypatch):
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    client.post(f"/groups/{group_id}/expenses", json={"payer": "Asha", "amount": "100.00"})
    assert "INR 34.00" in client.get(f"/groups/{group_id}/summary").json()["summary"]
