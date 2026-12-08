from fastapi.testclient import TestClient

from backend.core.registry import discover
from backend.main import app

# A fake browser that calls our app directly
client = TestClient(app)


# discover() should not load the removed hello feature
def test_discover_excludes_hello():
    names = [f.name for f in discover()]
    assert "hello" not in names
    assert "library" in names


# discover() should skip folders that start with "_" (the template)
def test_discover_skips_template():
    names = [f.name for f in discover()]
    assert "template" not in names


# GET /api/features should list active features and omit hello
def test_features_route():
    response = client.get("/api/features")
    assert response.status_code == 200
    names = [f["name"] for f in response.json()]
    assert "hello" not in names
    assert "library" in names


def test_removed_hello_route_is_not_found():
    response = client.get("/api/hello/")
    assert response.status_code == 404