from __future__ import annotations

import uuid

def test_create_and_get_task(client, auth_header):
    # Crear
    r = client.post("/tasks", json={"title": "Task A", "description": "desc"}, headers=auth_header)
    assert r.status_code == 201, r.text
    task = r.json()
    assert task["title"] == "Task A"
    task_id = task["id"]

    # Obtener
    r = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert r.status_code == 200
    assert r.json()["id"] == task_id


def test_list_pagination(client, auth_header):
    # Crear 3 tareas
    for i in range(3):
        client.post("/tasks", json={"title": f"T{i}"}, headers=auth_header)

    r = client.get("/tasks?limit=2&offset=0", headers=auth_header)
    assert r.status_code == 200
    data = r.json()
    assert data["limit"] == 2
    assert data["total"] >= 3
    assert len(data["items"]) == 2


def test_update_and_delete(client, auth_header):
    # Crear
    r = client.post("/tasks", json={"title": "Temp"}, headers=auth_header)
    task_id = r.json()["id"]

    # Update
    r = client.put(f"/tasks/{task_id}", json={"status": "completed", "title": "New"}, headers=auth_header)
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
    assert r.json()["title"] == "New"

    # Delete
    r = client.delete(f"/tasks/{task_id}", headers=auth_header)
    assert r.status_code == 204

    # Confirmar inexistencia
    r = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert r.status_code == 404
