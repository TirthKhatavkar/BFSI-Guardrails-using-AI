import pytest


@pytest.fixture(autouse=True)
def _log_to_tmp(tmp_path, monkeypatch):
    monkeypatch.setenv("GUARD_LOG", str(tmp_path / "decisions.jsonl"))
