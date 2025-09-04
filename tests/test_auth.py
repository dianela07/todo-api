from __future__ import annotations

import uuid

def test_register_and_login(client):
    # Registro
    payload = {"username": "alice", "password": "s3cretpass", "email": "alice@example.com"}
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert "id" in data and data["username"] == "alice"

    # Login
    r = client.post("/auth/token", data={"username": "alice", "password": "s3cretpass"})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    assert token


def test_login_wrong_password(client):
    # Usuario inexistente o password incorrecto
    r = client.post("/auth/token", data={"username": "idontexist", "password": "bad"})
    assert r.status_code == 401
