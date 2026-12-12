from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_guard_stub():
    response = client.post(
        "/guard",
        json={"session_id": "test-001", "text": "How do I update PAN details?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["action"] == "allow"
    assert body["findings"] == []
    assert body["rule_version"] == "day1-stub"
