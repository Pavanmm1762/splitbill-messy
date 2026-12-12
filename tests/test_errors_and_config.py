from fastapi.testclient import TestClient

from app.config import currency_label, database_path


def test_unexpected_errors_are_logged_without_exposing_details(client, monkeypatch, caplog):
    def broken_lookup(group_id):
        raise RuntimeError("private database detail")

    monkeypatch.setattr("app.services.db.get_group", broken_lookup)
    with TestClient(client.app, raise_server_exceptions=False) as failing_client:
        response = failing_client.get("/groups/1")
    assert response.status_code == 500
    assert response.json() == {"detail": "internal server error"}
    assert "private database detail" in caplog.text


def test_setting_defaults_and_legacy_fallbacks(monkeypatch):
    for variable in ("SPLITBILL_DB", "DB_PATH", "SPLITBILL_CURRENCY", "CURRENCY"):
        monkeypatch.delenv(variable, raising=False)
    assert database_path() == "splitbill.db"
    assert currency_label() == "Rs"
    monkeypatch.setenv("DB_PATH", "legacy.db")
    monkeypatch.setenv("CURRENCY", "INR")
    assert database_path() == "legacy.db"
    assert currency_label() == "INR"
    monkeypatch.setenv("SPLITBILL_DB", "preferred.db")
    monkeypatch.setenv("SPLITBILL_CURRENCY", "₹")
    assert database_path() == "preferred.db"
    assert currency_label() == "₹"
