import os
import tempfile
import pytest
from app import create_app
from app.extensions import db

@pytest.fixture()
def client(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///" + path.replace("\\", "/"))
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client
    os.unlink(path)

def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"
