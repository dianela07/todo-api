# 📋 API de Lista de Tareas (TODO) - FastAPI + PostgreSQL

Una API REST robusta y escalable para gestión de tareas, construida con FastAPI y PostgreSQL. Diseñada para entornos productivos con alta concurrencia y grandes volúmenes de datos.

## 🚀 Características

- **Autenticación JWT** segura con hash de contraseñas
- **CRUD completo** de tareas con verificación de ownership
- **Paginación eficiente** para grandes volúmenes de datos
- **Connection pooling** para alta concurrencia
- **Validación de datos** con Pydantic v2
- **Tests automatizados** con pytest
- **Logging configurable** para monitorización
- **Documentación interactiva** automática (Swagger/ReDoc)

## 🛠️ Tecnologías Utilizadas

- **Python 3.9+** - Lenguaje de programación
- **FastAPI** - Framework web moderno y rápido
- **PostgreSQL** - Base de datos relacional
- **SQLAlchemy 2.0** - ORM para Python
- **JWT** - Autenticación con tokens
- **bcrypt** - Hash de contraseñas
- **Pytest** - Framework de testing
- **Uvicorn** - Servidor ASGI

## 📋 Requisitos Previos

- Python 3.9 o superior
- PostgreSQL 13 o superior
- pip (gestor de paquetes de Python)

## ⚙️ Instalación y Configuración

### 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd todo-backend
```

### 2. Crear entorno virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar base de datos PostgreSQL

```bash
# Conectarse a PostgreSQL
sudo -u postgres psql

# Crear base de datos y usuario
CREATE USER todo_user WITH PASSWORD 'todo_password';
CREATE DATABASE todo_db OWNER todo_user;
GRANT ALL PRIVILEGES ON DATABASE todo_db TO todo_user;

# Habilitar extensión UUID
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

### 5. Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql+psycopg2://todo_user:todo_password@localhost:5432/todo_db
SECRET_KEY=tu-clave-secreta-muy-segura-aqui-cambiar-en-produccion
LOG_LEVEL=INFO
ENABLE_CREATE_ALL=1
CORS_ALLOW_ORIGINS=http://localhost:3000,http://localhost:8000
```

### 6. Ejecutar la aplicación

```bash
uvicorn app.main:app --reload
```

La aplicación estará disponible en: http://localhost:8000

## 📚 Documentación de la API

Una vez ejecutada la aplicación, accede a la documentación interactiva:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Ejecución de Tests

### Configurar base de datos de pruebas

```bash
# Crear base de datos de pruebas
sudo -u postgres psql -c "CREATE DATABASE todo_test;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE todo_test TO todo_user;"
```

### Ejecutar tests

```bash
# Todas las pruebas
pytest

# Pruebas específicas
pytest tests/test_auth.py
pytest tests/test_tasks.py -v
```

## 📖 Ejemplos de Uso

### 1. Registrar usuario

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"mi_usuario","password":"mi_contraseña","email":"usuario@ejemplo.com"}'
```

### 2. Obtener token de acceso

```bash
curl -X POST "http://localhost:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=mi_usuario&password=mi_contraseña"
```

### 3. Crear una tarea (usar token obtenido)

```bash
curl -X POST "http://localhost:8000/tasks" \
  -H "Authorization: Bearer <TU_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Mi primera tarea","description":"Esta es una tarea de prueba"}'
```

### 4. Listar tareas

```bash
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer <TU_TOKEN>"
```

### 5. Actualizar tarea

```bash
curl -X PUT "http://localhost:8000/tasks/<TASK_ID>" \
  -H "Authorization: Bearer <TU_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Título actualizado","status":"completed"}'
```

### 6. Eliminar tarea

```bash
curl -X DELETE "http://localhost:8000/tasks/<TASK_ID>" \
  -H "Authorization: Bearer <TU_TOKEN>"
```

## 🏗️ Estructura del Proyecto

```
todo-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Punto de entrada de la aplicación
│   ├── database.py          # Configuración de base de datos
│   ├── models.py            # Modelos SQLAlchemy
│   ├── schemas.py           # Esquemas Pydantic
│   ├── crud.py              # Operaciones de base de datos
│   ├── auth.py              # Utilidades de autenticación
│   ├── dependencies.py      # Dependencias de FastAPI
│   └── exceptions.py        # Manejo de errores
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Configuración de pytest
│   ├── test_auth.py         # Tests de autenticación
│   └── test_tasks.py        # Tests de tareas
├── .env                     # Variables de entorno
├── requirements.txt         # Dependencias de Python
└── README.md
```

## ⚡ Consideraciones de Implementación

### Alta Concurrencia
- Connection pooling configurado con SQLAlchemy
- Límites de paginación para evitar sobrecarga
- Índices en campos de consulta frecuente

### Seguridad
- Autenticación JWT con expiración
- Hash de contraseñas con bcrypt
- Verificación de ownership en todas las operaciones
- Validación de datos de entrada con Pydantic

### Manejo de Errores
- Excepciones específicas por tipo de error
- Respuestas HTTP adecuadas para cada scenario
- Logging de errores para auditoría

## 🔜 Próximas Mejoras

- [ ] Migraciones de base de datos con Alembic
- [ ] Dockerizar la aplicación
- [ ] Implementar rate limiting
- [ ] Añadir sistema de caché
- [ ] Implementar CI/CD
- [ ] Añadir monitorización y métricas

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🤝 Contribución

Las contribuciones son bienvenidas. Por favor, lee las guías de contribución antes de enviar un pull request.

## 📞 Soporte

Si tienes preguntas o problemas, abre un issue en el repositorio o contacta al equipo de desarrollo.

---

**¡Gracias por usar nuestra API de Lista de Tareas!** 🎉

