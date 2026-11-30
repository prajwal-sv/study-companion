import uuid

from fastapi.testclient import TestClient

from backend.main import app

# A fake browser that calls our app directly
client = TestClient(app)

# Make a new random email each time, so tests never clash with old users
def new_email():
    return f"{uuid.uuid4().hex[:8]}@example.com"

def test_register():
    response = client.post("/api/auth/register" , json ={"email":new_email(),"password":"secret123"})
    assert response.status_code == 200

def test_register_twice() :
    data = {"email": new_email(), "password": "secret123"}
    client.post("/api/auth/register", json=data)
    response = client.post("/api/auth/register", json=data)
    assert response.status_code == 400

def test_login_ok():
    data = {"email": new_email(), "password": "secret123"}
    client.post("/api/auth/register", json=data)
    response = client.post("/api/auth/login", json=data)
    assert response.status_code == 200
    assert "access_token" in response.json()


# Login with a wrong password should be refused
def test_login_wrong_password():
    email = new_email()
    client.post("/api/auth/register", json={"email": email, "password": "secret123"})
    response = client.post("/api/auth/login", json={"email": email, "password": "wrong"})
    assert response.status_code == 401