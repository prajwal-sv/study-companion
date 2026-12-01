from fastapi.testclient import TestClient

from backend.core.registry import discover
from backend.main import app

# A fake browser that calls our app directly
client = TestClient(app)


# discover() should find the hello feature
def test_discover_finds_hello():
    names = [f.name for f in discover()]
    assert "hello" in names


# discover() should skip folders that start with "_" (the template)
def test_discover_skips_template():
    names = [f.name for f in discover()]
    assert "template" not in names


# GET /api/features should list the hello feature
def test_features_route():
    response = client.get("/api/features")
    assert response.status_code == 200
    names = [f["name"] for f in response.json()]
    assert "hello" in names

# The hello feature's own route should work at /api/hello/
def test_hello_route():
    response = client.get("/api/hello/")
    assert response.status_code == 200