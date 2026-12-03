# Plataforma Web - Universidad Tecnológica XYZ (PA3)

Proyecto académico universitario basado en una **arquitectura de microservicios RESTful independientes** construida con **Python 3.10+**, **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2**, **PostgreSQL** y **Docker Compose**.

Cada dominio de negocio (`Estudiantes` y `Cursos`) opera como un servicio desacoplado con su propia base de datos PostgreSQL (**Database per Service**), su propio `Dockerfile`, configuración independiente y suite de pruebas automatizadas con **Pytest + HTTPX** sobre SQLite en memoria.

---

## Arquitectura del Sistema

```mermaid
flowchart LR
    Client["Cliente Web / Postman / Swagger UI"]

    subgraph EstudiantesDomain["Dominio Estudiantes (Red: estudiantes-net)"]
        EstAPI["estudiantes-service<br/>FastAPI + Uvicorn<br/>Puerto 8001"]
        EstDB[("db-estudiantes<br/>PostgreSQL 16<br/>Puerto host: 5433")]
        EstVol[/"Volumen persistente<br/>postgres_estudiantes_data"/]
        EstAPI --> EstDB
        EstDB --- EstVol
    end

    subgraph CursosDomain["Dominio Cursos (Red: cursos-net)"]
        CurAPI["cursos-service<br/>FastAPI + Uvicorn<br/>Puerto 8002"]
        CurDB[("db-cursos<br/>PostgreSQL 16<br/>Puerto host: 5434")]
        CurVol[/"Volumen persistente<br/>postgres_cursos_data"/]
        CurAPI --> CurDB
        CurDB --- CurVol
    end

    Client -->|"/api/v1/estudiantes"| EstAPI
    Client -->|"/api/v1/cursos"| CurAPI
```

### Decisiones de Arquitectura
- **Microservicios independientes (Monorepo):** Cada servicio tiene su propio código fuente, `requirements.txt`, `Dockerfile`, variables de entorno y suite de pruebas.
- **Database per Service:** `db-estudiantes` y `db-cursos` corren en contenedores y redes Docker separadas con volúmenes persistentes independientes.
- **Arquitectura en capas dentro de cada servicio:**
  - `api/v1/`: Controladores HTTP, versionamiento `/api/v1/...`, códigos de estado REST (`200`, `201`, `204`, `404`, `409`, `422`).
  - `services/`: Lógica de negocio y validación de reglas de unicidad/existencia.
  - `repositories/`: Acceso a datos encapsulado sobre SQLAlchemy 2.0.
  - `models/` y `schemas/`: Entidades ORM y contratos de entrada/salida con Pydantic v2.
- **Pruebas rápidas y aisladas:** Los tests usan SQLite en memoria (`sqlite:///:memory:`) con `StaticPool` e inyección de dependencias (`dependency_overrides`), por lo que corren en milisegundos sin requerir Docker activo.

---

## Stack Tecnológico

| Componente | Tecnología |
| --- | --- |
| Lenguaje | Python 3.10+ (Docker sobre `python:3.12-slim`) |
| Framework Web / ASGI | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 |
| Validación y Configuración | Pydantic v2 + `pydantic-settings` + `email-validator` |
| Base de Datos | PostgreSQL 16 (instancias independientes vía Docker Compose) |
| Pruebas Automatizadas | Pytest + HTTPX (SQLite en memoria) |
| Contenedores | Docker + Docker Compose |

---

## Estructura del Proyecto

```text
PA3_SullcapumaLunaJarelAntony/
├── .gitignore
├── docker-compose.yml
├── README.md
├── estudiantes-service/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── .env.example
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── api/v1/estudiantes.py
│   │   ├── core/config.py
│   │   ├── db/database.py
│   │   ├── models/estudiante.py
│   │   ├── repositories/estudiante_repository.py
│   │   ├── schemas/estudiante.py
│   │   └── services/estudiante_service.py
│   └── tests/
│       ├── conftest.py
│       └── test_estudiantes.py
└── cursos-service/
    ├── Dockerfile
    ├── .dockerignore
    ├── .env.example
    ├── pytest.ini
    ├── requirements.txt
    ├── app/
    │   ├── main.py
    │   ├── api/v1/cursos.py
    │   ├── core/config.py
    │   ├── db/database.py
    │   ├── models/curso.py
    │   ├── repositories/curso_repository.py
    │   ├── schemas/curso.py
    │   └── services/curso_service.py
    └── tests/
        ├── conftest.py
        └── test_cursos.py
```

---

## Documentación Interactiva (Swagger / ReDoc)

Una vez levantados los microservicios, accede directamente a la documentación OpenAPI generada automáticamente:

| Microservicio | Swagger UI | ReDoc | Health Check |
| --- | --- | --- | --- |
| **Estudiantes** (`8001`) | http://localhost:8001/docs | http://localhost:8001/redoc | http://localhost:8001/health |
| **Cursos** (`8002`) | http://localhost:8002/docs | http://localhost:8002/redoc | http://localhost:8002/health |

---

## Endpoints de la API

### 1. Microservicio de Estudiantes (`http://localhost:8001`)

| Método | Ruta | Descripción | Códigos HTTP |
| --- | --- | --- | --- |
| `POST` | `/api/v1/estudiantes` | Registrar un estudiante | `201`, `409`, `422` |
| `GET` | `/api/v1/estudiantes` | Listar todos los estudiantes (`skip`, `limit`) | `200` |
| `GET` | `/api/v1/estudiantes/{id}` | Consultar estudiante por ID | `200`, `404`, `422` |
| `PUT` | `/api/v1/estudiantes/{id}` | Actualizar datos de un estudiante | `200`, `404`, `409`, `422` |
| `DELETE` | `/api/v1/estudiantes/{id}` | Eliminar un estudiante | `204`, `404`, `422` |

**Ejemplo JSON (`POST /api/v1/estudiantes`):**
```json
{
  "codigo": "EST001",
  "nombre": "Ana María",
  "apellido": "Pérez Gómez",
  "correo": "ana.perez@xyz.edu.pe",
  "carrera": "Ingeniería de Sistemas"
}
```

### 2. Microservicio de Cursos (`http://localhost:8002`)

| Método | Ruta | Descripción | Códigos HTTP |
| --- | --- | --- | --- |
| `POST` | `/api/v1/cursos` | Registrar un curso | `201`, `409`, `422` |
| `GET` | `/api/v1/cursos` | Listar todos los cursos (`skip`, `limit`) | `200` |
| `GET` | `/api/v1/cursos/{id}` | Consultar curso por ID | `200`, `404`, `422` |
| `PUT` | `/api/v1/cursos/{id}` | Actualizar datos de un curso | `200`, `404`, `409`, `422` |
| `DELETE` | `/api/v1/cursos/{id}` | Eliminar un curso | `204`, `404`, `422` |

**Ejemplo JSON (`POST /api/v1/cursos`):**
```json
{
  "codigo_curso": "CUR101",
  "nombre_curso": "Desarrollo de Aplicaciones Web",
  "creditos_curso": 4,
  "docente_curso": "Mg. Carlos Salazar"
}
```

---

## Ejecución con Docker Compose (Recomendado)

### Prerrequisitos
- Docker Desktop / Docker Engine con Docker Compose v2 instalado y en ejecución.

### 1. Levantar toda la plataforma (Bases de datos + Microservicios)
Desde la raíz del proyecto:
```bash
docker compose up --build -d
```

### 2. Verificar el estado de los contenedores
```bash
docker compose ps
```

### 3. Ver logs en tiempo real
```bash
docker compose logs -f estudiantes-service cursos-service
```

### 4. Detener los servicios
```bash
# Detiene los contenedores conservando los datos en volúmenes persistentes
docker compose down

# Detiene y elimina también los volúmenes de PostgreSQL
docker compose down -v
```

---

## Ejecución Local (Sin contenedores para las APIs)

Puedes levantar únicamente las bases de datos PostgreSQL con Docker y ejecutar los microservicios en tu máquina local:

### 1. Levantar las bases de datos PostgreSQL
```bash
docker compose up -d db-estudiantes db-cursos
```

### 2. Ejecutar el Microservicio de Estudiantes (puerto `8001`)

**Windows (PowerShell):**
```powershell
cd estudiantes-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

**Linux / macOS:**
```bash
cd estudiantes-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### 3. Ejecutar el Microservicio de Cursos (puerto `8002`)

En una segunda terminal:

**Windows (PowerShell):**
```powershell
cd cursos-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

**Linux / macOS:**
```bash
cd cursos-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

---

## Pruebas Automatizadas con Pytest + HTTPX

Las pruebas utilizan **SQLite en memoria** y se ejecutan de forma totalmente independiente **sin necesidad de tener Docker ni PostgreSQL levantados**.

### Ejecutar pruebas de `estudiantes-service`
```powershell
cd estudiantes-service
.\.venv\Scripts\Activate.ps1
pytest
```

### Ejecutar pruebas de `cursos-service`
```powershell
cd cursos-service
.\.venv\Scripts\Activate.ps1
pytest
```

### Ejecutar pruebas dentro de los contenedores Docker (opcional)
```bash
docker compose exec estudiantes-service pytest
docker compose exec cursos-service pytest
```

### Cobertura de escenarios verificados
- Operaciones CRUD completas (`POST`, `GET` lista + paginación, `GET /{id}`, `PUT /{id}`, `DELETE /{id}`).
- Validaciones Pydantic v2 (`422 Unprocessable Entity`): correos inválidos, campos vacíos/blancos, créditos menores o iguales a cero (`<= 0`).
- Reglas de negocio y unicidad (`409 Conflict`): códigos y correos duplicados en creación y actualización.
- Recursos inexistentes (`404 Not Found`) en consulta, actualización y eliminación.
- Endpoints de salud (`/health`) y raíz (`/`).
