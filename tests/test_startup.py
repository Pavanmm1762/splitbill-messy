import runpy
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("entrypoint", ["main.py", "app/main.py"])
def test_python_entrypoints_start_a_working_app(entrypoint, tmp_path, monkeypatch):
    project = Path(__file__).resolve().parent.parent
    script = project / entrypoint
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "startup.db"))
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.chdir(script.parent)

    # Exercise the real script startup without leaving a server or socket running.
    with patch("uvicorn.run") as start_server:
        runpy.run_path(str(script), run_name="__main__")

    start_server.assert_called_once()
    assert start_server.call_args.kwargs == {"host": "127.0.0.1", "port": 8000}
    application = start_server.call_args.args[0]
    with TestClient(application) as client:
        response = client.post("/groups", json={"name": "Startup check", "participants": ["Dev"]})
        assert response.status_code == 201
        group_id = response.json()["id"]
        assert client.get(f"/groups/{group_id}/settlement").json() == {"transfers": []}
