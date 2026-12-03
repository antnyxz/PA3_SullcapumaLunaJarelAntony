import httpx
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.schemas.estudiante import EstudianteCreate
from app.services.estudiante_service import EstudianteService

BASE_URL = "/api/v1/estudiantes"

ESTUDIANTE_PAYLOAD = {
    "codigo": "EST001",
    "nombre": "Ana María",
    "apellido": "Pérez Gómez",
    "correo": "ana.perez@xyz.edu.pe",
    "carrera": "Ingeniería de Sistemas",
}

ESTUDIANTE_PAYLOAD_2 = {
    "codigo": "EST002",
    "nombre": "Carlos Eduardo",
    "apellido": "Quispe Torres",
    "correo": "carlos.quispe@xyz.edu.pe",
    "carrera": "Ingeniería de Software",
}


# ---------------------------------------------------------------------------
# Pruebas unitarias (Schemas y Service)
# ---------------------------------------------------------------------------


def test_schema_normaliza_espacios_y_correo() -> None:
    esquema = EstudianteCreate(
        codigo="  EST010  ",
        nombre="  Lucía  ",
        apellido="  Mendoza  ",
        correo="  LUCIA.MENDOZA@XYZ.EDU.PE  ",
        carrera="  Ciencia de Datos  ",
    )
    assert esquema.codigo == "EST010"
    assert esquema.nombre == "Lucía"
    assert esquema.apellido == "Mendoza"
    assert str(esquema.correo) == "lucia.mendoza@xyz.edu.pe"
    assert esquema.carrera == "Ciencia de Datos"


def test_schema_rechaza_correo_invalido() -> None:
    with pytest.raises(ValidationError):
        EstudianteCreate(
            codigo="EST011",
            nombre="Pedro",
            apellido="Rojas",
            correo="correo-invalido",
            carrera="Ingeniería Industrial",
        )


def test_service_registrar_y_validar_duplicado_y_404(db_session: Session) -> None:
    payload = EstudianteCreate(**ESTUDIANTE_PAYLOAD)
    creado = EstudianteService.registrar_estudiante(db_session, payload)
    assert creado.id is not None
    assert creado.codigo == "EST001"

    with pytest.raises(HTTPException) as exc_duplicado:
        EstudianteService.registrar_estudiante(db_session, payload)
    assert exc_duplicado.value.status_code == 409

    with pytest.raises(HTTPException) as exc_404:
        EstudianteService.obtener_estudiante(db_session, 9999)
    assert exc_404.value.status_code == 404


# ---------------------------------------------------------------------------
# Pruebas de integración HTTP (Health y CRUD completo)
# ---------------------------------------------------------------------------


def test_health_y_root(client: httpx.Client) -> None:
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json() == {
        "status": "ok",
        "service": "estudiantes-service",
    }

    res_root = client.get("/")
    assert res_root.status_code == 200
    assert res_root.json()["docs"] == "/docs"


def test_crear_estudiante_exitoso(client: httpx.Client) -> None:
    response = client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["codigo"] == ESTUDIANTE_PAYLOAD["codigo"]
    assert data["nombre"] == ESTUDIANTE_PAYLOAD["nombre"]
    assert data["apellido"] == ESTUDIANTE_PAYLOAD["apellido"]
    assert data["correo"] == ESTUDIANTE_PAYLOAD["correo"]
    assert data["carrera"] == ESTUDIANTE_PAYLOAD["carrera"]


def test_crear_estudiante_codigo_duplicado_retorna_409(
    client: httpx.Client,
) -> None:
    assert client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD).status_code == 201

    duplicado = {
        **ESTUDIANTE_PAYLOAD_2,
        "codigo": ESTUDIANTE_PAYLOAD["codigo"],
    }
    response = client.post(BASE_URL, json=duplicado)
    assert response.status_code == 409
    assert "código" in response.json()["detail"].lower()


def test_crear_estudiante_correo_duplicado_retorna_409(
    client: httpx.Client,
) -> None:
    assert client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD).status_code == 201

    duplicado = {
        **ESTUDIANTE_PAYLOAD_2,
        "correo": ESTUDIANTE_PAYLOAD["correo"].upper(),
    }
    response = client.post(BASE_URL, json=duplicado)
    assert response.status_code == 409
    assert "correo" in response.json()["detail"].lower()


def test_crear_estudiante_datos_invalidos_retorna_422(
    client: httpx.Client,
) -> None:
    payload_invalido = {
        "codigo": "   ",
        "nombre": "Ana",
        "apellido": "Pérez",
        "correo": "no-es-un-email",
        "carrera": "",
    }
    response = client.post(BASE_URL, json=payload_invalido)
    assert response.status_code == 422
    body = response.json()
    assert "detail" in body
    assert "errors" in body
    assert len(body["errors"]) >= 3


def test_listar_estudiantes_vacio_y_con_registros(client: httpx.Client) -> None:
    res_vacio = client.get(BASE_URL)
    assert res_vacio.status_code == 200
    assert res_vacio.json() == []

    client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD)
    client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD_2)

    res_lista = client.get(BASE_URL)
    assert res_lista.status_code == 200
    items = res_lista.json()
    assert len(items) == 2
    assert [e["codigo"] for e in items] == ["EST001", "EST002"]

    res_paginado = client.get(f"{BASE_URL}?skip=1&limit=1")
    assert res_paginado.status_code == 200
    assert len(res_paginado.json()) == 1
    assert res_paginado.json()[0]["codigo"] == "EST002"


def test_obtener_estudiante_por_id_y_no_encontrado(
    client: httpx.Client,
) -> None:
    creado = client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD).json()

    res_ok = client.get(f"{BASE_URL}/{creado['id']}")
    assert res_ok.status_code == 200
    assert res_ok.json() == creado

    res_404 = client.get(f"{BASE_URL}/999")
    assert res_404.status_code == 404
    assert "no encontrado" in res_404.json()["detail"].lower()


def test_actualizar_estudiante_exitoso_y_errores(client: httpx.Client) -> None:
    est1 = client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD).json()
    est2 = client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD_2).json()

    # Actualización manteniendo su mismo código y cambiando carrera/nombre
    actualizado_payload = {
        "codigo": est1["codigo"],
        "nombre": "Ana María Sofía",
        "apellido": est1["apellido"],
        "correo": est1["correo"],
        "carrera": "Ingeniería Informática",
    }
    res_ok = client.put(f"{BASE_URL}/{est1['id']}", json=actualizado_payload)
    assert res_ok.status_code == 200
    assert res_ok.json()["nombre"] == "Ana María Sofía"
    assert res_ok.json()["carrera"] == "Ingeniería Informática"

    # Conflicto al intentar tomar el código de otro estudiante
    res_conflicto_codigo = client.put(
        f"{BASE_URL}/{est1['id']}",
        json={**actualizado_payload, "codigo": est2["codigo"]},
    )
    assert res_conflicto_codigo.status_code == 409

    # Conflicto al intentar tomar el correo de otro estudiante
    res_conflicto_correo = client.put(
        f"{BASE_URL}/{est1['id']}",
        json={**actualizado_payload, "correo": est2["correo"]},
    )
    assert res_conflicto_correo.status_code == 409

    # ID inexistente -> 404
    res_404 = client.put(f"{BASE_URL}/999", json=actualizado_payload)
    assert res_404.status_code == 404


def test_eliminar_estudiante_exitoso_y_no_encontrado(
    client: httpx.Client,
) -> None:
    creado = client.post(BASE_URL, json=ESTUDIANTE_PAYLOAD).json()

    res_delete = client.delete(f"{BASE_URL}/{creado['id']}")
    assert res_delete.status_code == 204
    assert res_delete.content == b""

    res_get = client.get(f"{BASE_URL}/{creado['id']}")
    assert res_get.status_code == 404

    res_delete_404 = client.delete(f"{BASE_URL}/{creado['id']}")
    assert res_delete_404.status_code == 404
