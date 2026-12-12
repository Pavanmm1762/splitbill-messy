# SplitBill

A FastAPI service for recording group expenses and calculating who pays whom. Data is stored in SQLite.

## Setup and run

Use Python 3.11 or newer. Python 3.14 is recommended for the pinned dependencies; the pinned Pydantic native dependency does not build on Python 3.15.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

On Windows, activate with `.venv\Scripts\activate` in Command Prompt. Interactive API documentation is available at `http://127.0.0.1:8000/docs` while the server runs.

You can also run `python app/main.py` or `python -m app.main` from the project folder. The Uvicorn CLI command remains available: `uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000`.

If an existing virtual environment uses Python 3.15 and Pydantic fails to build, use uv to create a separate compatible environment:

```bash
uv venv --python 3.14 .venv314
uv pip install --python .venv314/bin/python -r requirements.txt
deactivate
source .venv314/bin/activate
python main.py
```

Run `deactivate` only if another virtual environment is active. The project pins Python 3.14 for tools that read `.python-version`.

```bash
python -m app.demo
pytest
```

The demo uses a temporary database and prints Dev paying Asha ₹34.00 and Rhea paying Asha ₹33.00.

For the same code quality rules used by the workshop checker:

```bash
pip install ruff pytest-cov
ruff check app tests main.py seed_data.py
ruff format --check app tests main.py seed_data.py
pytest --cov=app --cov-report=term-missing
```

Ruff checks E, F, I, and B rules with a 100-character line limit. Coverage must reach 100% of application lines, excluding the standalone demo. These checks also run in GitHub Actions.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/groups` | Create a group with `name` and ordered `participants` |
| GET | `/groups/{id}` | Read a group |
| POST | `/groups/{id}/expenses` | Record `payer`, `amount`, optional `description`, and optional `participants` |
| GET | `/groups/{id}/settlement` | Return `{transfers: [{from, to, amount}]}` |
| GET | `/groups/{id}/summary` | Return a readable `{summary}` |

Example request bodies:

```json
{"name": "Friday dinner", "participants": ["Dev", "Rhea", "Asha"]}
```

```json
{"payer": "Asha", "amount": "100.00", "description": "dinner"}
```

Amounts must be positive strings with exactly two decimal places. Numeric values, currency symbols, scientific notation, NaN, and infinity are rejected. Names must be nonblank and are stored exactly as supplied, including whitespace and apostrophes. Participants must be unique group members. Omitting participants, or passing null, selects the entire group in its stored order; an explicit empty list is rejected.

Splits allocate equal whole rupees, then give up to ₹1 of the remainder to each earlier participant. The payer receives credit for the full payment and pays their own share if included. For fractional amounts, the final fraction goes to the next participant in order: ₹100.50 across three people becomes ₹34.00, ₹33.50, and ₹33.00. This extends the whole rupee examples in [SPEC.md](SPEC.md) while preserving every paise.

Missing groups return 404. Invalid bodies return 422; unknown members return 400. Unexpected errors are logged and return a generic 500 response.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `SPLITBILL_DB` | `splitbill.db` | SQLite file path; legacy `DB_PATH` is a fallback |
| `SPLITBILL_CURRENCY` | `Rs` | Summary currency label; legacy `CURRENCY` is a fallback |

The database parent directory must exist and be writable. Tables and indexes are initialized when the application starts. Existing starter databases remain readable; existing tables do not acquire new constraints automatically. Previously stored invalid expenses need correction before settlement.

## Code organization

- [models.py](app/models.py): validated request and response schemas.
- [routes_groups.py](app/routes_groups.py) and [routes_expenses.py](app/routes_expenses.py): HTTP endpoints.
- [services.py](app/services.py): group lookup, membership checks, and application operations.
- [settlement_engine.py](app/settlement_engine.py) and [currency_utils.py](app/currency_utils.py): exact money allocation and repayment calculation.
- [db.py](app/db.py): parameterized SQLite access, transactions, and connection cleanup.
- [config.py](app/config.py), [exceptions.py](app/exceptions.py), and [notifications.py](app/notifications.py): shared settings, errors, and summaries.
- [tests/](tests/): API contract, settlement, validation, and persistence checks.

This service has no authentication or group access controls. The run command binds to localhost; public multi-user hosting requires an access-control design.

Original workshop material remains in [STARTER.md](STARTER.md), [COMMANDS.md](COMMANDS.md), and [onboarding/](onboarding/).
