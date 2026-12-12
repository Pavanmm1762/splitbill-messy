"""Calculate balances and repayments without floating point rounding."""

from app.currency_utils import as_money, split_shares, to_paise


def balances_for(expenses: list[dict], members: list[str]) -> dict[str, int]:
    balances = dict.fromkeys(members, 0)
    for expense in expenses:
        amount = to_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += amount
        for person, share in zip(
            participants, split_shares(amount, len(participants)), strict=True
        ):
            balances[person] -= share
    return balances


def settle(expenses: list[dict], members: list[str]) -> list[dict]:
    balances = balances_for(expenses, members)
    debtors = sorted((-amount, name) for name, amount in balances.items() if amount < 0)
    creditors = sorted((amount, name) for name, amount in balances.items() if amount > 0)
    transfers = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        owed, debtor = debtors[i]
        due, creditor = creditors[j]
        paid = min(owed, due)
        transfers.append({"from": debtor, "to": creditor, "amount": as_money(paid)})
        debtors[i] = (owed - paid, debtor)
        creditors[j] = (due - paid, creditor)
        if owed == paid:
            i += 1
        if due == paid:
            j += 1
    return transfers
