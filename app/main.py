"""
Punto de entrada de la aplicación FastAPI.
Incluye:
- Endpoints de auth (registro y token)
- Endpoints de tasks con paginación
- Logging y middlewares básicos
- Creación de tablas automática en entorno dev (opcional)
"""

from __future__ import annotations

import logging
import os
import uuid
import sys
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Depends, status, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import schemas, crud
from app.database import Base, engine, get_db
from app.dependencies import get_current_user
from app.exceptions import not_found, bad_request
from app.auth import create_access_token

# Añadir el directorio raíz al path de Python
current_dir = Path(__file__).parent
root_dir = current_dir.parent
sys.path.append(str(root_dir))



# ---------- Logging básico ----------
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO"),
)
logger = logging.getLogger("todo_app")

# ---------- App ----------
app = FastAPI(title="TODO API", version="1.0.0", docs_url="/docs", redoc_url="/redoc")

# CORS (ajustar en producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# En entornos de desarrollo, opcionalmente crear tablas si no existen
if os.getenv("ENABLE_CREATE_ALL", "1") == "1":
    Base.metadata.create_all(bind=engine)

# ---------- RUTA RAIZ ----------
from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def read_root():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>API de Lista de Tareas</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
                color: #333;
            }
            .header {
                text-align: center;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 10px;
                margin-bottom: 30px;
            }
            .card {
                background: white;
                padding: 20px;
                margin: 15px 0;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .endpoint {
                background: #f8f9fa;
                padding: 10px;
                margin: 8px 0;
                border-left: 4px solid #667eea;
                border-radius: 4px;
            }
            .method {
                display: inline-block;
                padding: 4px 8px;
                border-radius: 4px;
                font-weight: bold;
                margin-right: 10px;
            }
            .post { background: #49cc90; color: white; }
            .get { background: #61affe; color: white; }
            .put { background: #fca130; color: white; }
            .delete { background: #f93e3e; color: white; }
            .links {
                text-align: center;
                margin-top: 30px;
            }
            .links a {
                display: inline-block;
                margin: 0 10px;
                padding: 10px 20px;
                background: #667eea;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                transition: background 0.3s;
            }
            .links a:hover {
                background: #5a67d8;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🚀 API de Lista de Tareas</h1>
            <p>Bienvenido a tu API personal para gestionar tareas</p>
        </div>

        <div class="card">
            <h2>📚 Documentación</h2>
            <p>Explora la documentación interactiva de la API:</p>
            <div class="links">
                <a href="/docs" target="_blank">Swagger UI</a>
                <a href="/redoc" target="_blank">ReDoc</a>
            </div>
        </div>

        <div class="card">
            <h2>🔐 Autenticación</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <span>/auth/register</span> - Registrar nuevo usuario
            </div>
            <div class="endpoint">
                <span class="method post">POST</span>
                <span>/auth/token</span> - Obtener token de acceso
            </div>
        </div>

        <div class="card">
            <h2>✅ Tareas</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <span>/tasks</span> - Crear nueva tarea
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <span>/tasks</span> - Listar todas las tareas
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <span>/tasks/{id}</span> - Obtener tarea específica
            </div>
            <div class="endpoint">
                <span class="method put">PUT</span>
                <span>/tasks/{id}</span> - Actualizar tarea
            </div>
            <div class="endpoint">
                <span class="method delete">DELETE</span>
                <span>/tasks/{id}</span> - Eliminar tarea
            </div>
        </div>

        <div class="card">
            <h2>🛠️ Tecnologías</h2>
            <p>Esta API está construida con:</p>
            <ul>
                <li>FastAPI - Framework web moderno</li>
                <li>PostgreSQL - Base de datos</li>
                <li>SQLAlchemy - ORM</li>
                <li>JWT - Autenticación</li>
            </ul>
        </div>
    </body>
    </html>
    """
# ---------- AUTH ----------
@app.post("/auth/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED, tags=["auth"])
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        user = crud.create_user(db, user_in)
        return user
    except ValueError as e:
        raise bad_request(str(e))


@app.post("/auth/token", response_model=schemas.Token, tags=["auth"])
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    token = create_access_token(subject=user.username)
    return {"access_token": token, "token_type": "bearer"}


# ---------- TASKS ----------
@app.post("/tasks", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.create_task(db, owner_id=current_user.id, task_in=task_in)


@app.get("/tasks", response_model=schemas.PaginatedTasks, tags=["tasks"])
def list_tasks(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    items, total = crud.get_tasks(db, owner_id=current_user.id, limit=limit, offset=offset)
    return schemas.PaginatedTasks(items=items, total=total, limit=limit, offset=offset)


@app.get("/tasks/{task_id}", response_model=schemas.TaskOut, tags=["tasks"])
def get_task(task_id: uuid.UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    task = crud.get_task_by_id(db, owner_id=current_user.id, task_id=task_id)
    if not task:
        raise not_found("Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=schemas.TaskOut, tags=["tasks"])
def update_task(
    task_id: uuid.UUID,
    task_in: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    updated = crud.update_task(db, owner_id=current_user.id, task_id=task_id, task_in=task_in)
    if not updated:
        raise not_found("Task not found or not owned by user")
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: uuid.UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ok = crud.delete_task(db, owner_id=current_user.id, task_id=task_id)
    if not ok:
        raise not_found("Task not found or not owned by user")
    return None