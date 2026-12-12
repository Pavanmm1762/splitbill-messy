"""Run the dinner example against a disposable SQLite database."""

import os
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def show_dinner() -> None:
    with TestClient(create_app()) as client:
        created = client.post(
            "/groups", json={"name": "Friday dinner", "participants": ["Dev", "Rhea", "Asha"]}
        )
        created.raise_for_status()
        group_id = created.json()["id"]
        expense = client.post(
            f"/groups/{group_id}/expenses",
            json={"payer": "Asha", "amount": "100.00", "description": "dinner"},
        )
        expense.raise_for_status()
        response = client.get(f"/groups/{group_id}/settlement")
        response.raise_for_status()
        print("Asha paid ₹100.00. Dev owes ₹34.00 and Rhea owes ₹33.00.")
        for transfer in response.json()["transfers"]:
            print(f"{transfer['from']} pays {transfer['to']} ₹{transfer['amount']}")


def main() -> None:
    previous = os.environ.get("SPLITBILL_DB")
    try:
        with tempfile.TemporaryDirectory(prefix="splitbill-") as directory:
            os.environ["SPLITBILL_DB"] = str(Path(directory) / "demo.db")
            show_dinner()
    finally:
        if previous is None:
            os.environ.pop("SPLITBILL_DB", None)
        else:
            os.environ["SPLITBILL_DB"] = previous


if __name__ == "__main__":
    main()
