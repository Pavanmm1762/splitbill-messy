import pytest

from app.currency_utils import as_money, split_shares, to_paise
from app.settlement_engine import balances_for, settle


@pytest.mark.parametrize(
    "amount,count,expected",
    [
        (10000, 3, [3400, 3300, 3300]),
        (10100, 3, [3400, 3400, 3300]),
        (10050, 3, [3400, 3350, 3300]),
        (50, 3, [50, 0, 0]),
        (100, 5, [100, 0, 0, 0, 0]),
    ],
)
def test_split_preserves_money_and_order(amount, count, expected):
    assert split_shares(amount, count) == expected
    assert sum(expected) == amount


@pytest.mark.parametrize("paise", [1, 99, 100, 10050, 99999999999999999999999999999999])
def test_money_round_trip(paise):
    assert to_paise(as_money(paise)) == paise


@pytest.mark.parametrize("count", [0, -1])
def test_split_rejects_nonpositive_participant_count(count):
    with pytest.raises(ValueError, match="an expense needs participants"):
        split_shares(10000, count)


def test_signed_money_formatting():
    assert as_money(-105) == "-1.05"
    assert as_money(0) == "0.00"


def test_multiple_expenses_fully_settle():
    members = ["Dev", "Rhea", "Asha"]
    expenses = [
        {"payer": "Asha", "amount": "100.50", "participants": members},
        {"payer": "Dev", "amount": "40.00", "participants": ["Dev", "Rhea"]},
        {"payer": "Rhea", "amount": "1.01", "participants": members},
    ]
    balances = balances_for(expenses, members)
    assert sum(balances.values()) == 0
    for transfer in settle(expenses, members):
        paid = to_paise(transfer["amount"])
        assert transfer["from"] != transfer["to"]
        balances[transfer["from"]] += paid
        balances[transfer["to"]] -= paid
    assert all(amount == 0 for amount in balances.values())


def test_participant_order_controls_remainder():
    expense = {"payer": "Asha", "amount": "100.00", "participants": ["Rhea", "Dev", "Asha"]}
    assert balances_for([expense], ["Dev", "Rhea", "Asha"]) == {
        "Dev": -3300,
        "Rhea": -3400,
        "Asha": 6700,
    }


def test_missing_participants_in_engine_use_group_order():
    expense = {"payer": "Asha", "amount": "100.00", "participants": []}
    assert balances_for([expense], ["Dev", "Rhea", "Asha"]) == {
        "Dev": -3400,
        "Rhea": -3300,
        "Asha": 6700,
    }
