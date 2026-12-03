import httpx
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.schemas.curso import CursoCreate
from app.services.curso_service import CursoService

BASE_URL = "/api/v1/cursos"

CURSO_PAYLOAD = {
    "codigo_curso": "CUR101",
    "nombre_curso": "Desarrollo de Aplicaciones Web",
    "creditos_curso": 4,
    "docente_curso": "Mg. Carlos Salazar",
}

CURSO_PAYLOAD_2 = {
    "codigo_curso": "CUR202",
    "nombre_curso": "Arquitectura de Microservicios",
    "creditos_curso": 5,
    "docente_curso": "Dra. Patricia Rojas",
}


# ---------------------------------------------------------------------------
# Pruebas unitarias (Schemas y Service)
# ---------------------------------------------------------------------------


def test_schema_limpia_espacios_y_valida_creditos() -> None:
    esquema = CursoCreate(
        codigo_curso="  CUR301  ",
        nombre_curso="  Bases de Datos Distribuidas  ",
        creditos_curso=3,
        docente_curso="  Ing. Luis Fernández  ",
    )
    assert esquema.codigo_curso == "CUR301"
    assert esquema.nombre_curso == "Bases de Datos Distribuidas"
    assert esquema.creditos_curso == 3
    assert esquema.docente_curso == "Ing. Luis Fernández"


@pytest.mark.parametrize("creditos_invalidos", [0, -1, -10])
def test_schema_rechaza_creditos_no_positivos(creditos_invalidos: int) -> None:
    with pytest.raises(ValidationError):
        CursoCreate(
            codigo_curso="CUR999",
            nombre_curso="Curso de Prueba",
            creditos_curso=creditos_invalidos,
            docente_curso="Docente Test",
        )


def test_service_registrar_duplicado_y_404(db_session: Session) -> None:
    payload = CursoCreate(**CURSO_PAYLOAD)
    creado = CursoService.registrar_curso(db_session, payload)
    assert creado.id is not None
    assert creado.codigo_curso == "CUR101"

    with pytest.raises(HTTPException) as exc_duplicado:
        CursoService.registrar_curso(db_session, payload)
    assert exc_duplicado.value.status_code == 409

    with pytest.raises(HTTPException) as exc_404:
        CursoService.obtener_curso(db_session, 9999)
    assert exc_404.value.status_code == 404


# ---------------------------------------------------------------------------
# Pruebas de integración HTTP (Health y CRUD completo)
# ---------------------------------------------------------------------------


def test_health_y_root(client: httpx.Client) -> None:
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json() == {"status": "ok", "service": "cursos-service"}

    res_root = client.get("/")
    assert res_root.status_code == 200
    assert res_root.json()["docs"] == "/docs"


def test_crear_curso_exitoso(client: httpx.Client) -> None:
    response = client.post(BASE_URL, json=CURSO_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["codigo_curso"] == CURSO_PAYLOAD["codigo_curso"]
    assert data["nombre_curso"] == CURSO_PAYLOAD["nombre_curso"]
    assert data["creditos_curso"] == CURSO_PAYLOAD["creditos_curso"]
    assert data["docente_curso"] == CURSO_PAYLOAD["docente_curso"]


def test_crear_curso_codigo_duplicado_retorna_409(
    client: httpx.Client,
) -> None:
    assert client.post(BASE_URL, json=CURSO_PAYLOAD).status_code == 201

    duplicado = {
        **CURSO_PAYLOAD_2,
        "codigo_curso": CURSO_PAYLOAD["codigo_curso"],
    }
    response = client.post(BASE_URL, json=duplicado)
    assert response.status_code == 409
    assert "código" in response.json()["detail"].lower()


def test_crear_curso_datos_invalidos_retorna_422(client: httpx.Client) -> None:
    payload_invalido = {
        "codigo_curso": "",
        "nombre_curso": "   ",
        "creditos_curso": 0,
        "docente_curso": "Mg. Carlos Salazar",
    }
    response = client.post(BASE_URL, json=payload_invalido)
    assert response.status_code == 422
    body = response.json()
    assert "detail" in body
    assert "errors" in body
    assert len(body["errors"]) >= 3


def test_listar_cursos_vacio_y_con_registros(client: httpx.Client) -> None:
    res_vacio = client.get(BASE_URL)
    assert res_vacio.status_code == 200
    assert res_vacio.json() == []

    client.post(BASE_URL, json=CURSO_PAYLOAD)
    client.post(BASE_URL, json=CURSO_PAYLOAD_2)

    res_lista = client.get(BASE_URL)
    assert res_lista.status_code == 200
    items = res_lista.json()
    assert len(items) == 2
    assert [c["codigo_curso"] for c in items] == ["CUR101", "CUR202"]

    res_paginado = client.get(f"{BASE_URL}?skip=1&limit=1")
    assert res_paginado.status_code == 200
    assert len(res_paginado.json()) == 1
    assert res_paginado.json()[0]["codigo_curso"] == "CUR202"


def test_obtener_curso_por_id_y_no_encontrado(client: httpx.Client) -> None:
    creado = client.post(BASE_URL, json=CURSO_PAYLOAD).json()

    res_ok = client.get(f"{BASE_URL}/{creado['id']}")
    assert res_ok.status_code == 200
    assert res_ok.json() == creado

    res_404 = client.get(f"{BASE_URL}/999")
    assert res_404.status_code == 404
    assert "no encontrado" in res_404.json()["detail"].lower()


def test_actualizar_curso_exitoso_y_errores(client: httpx.Client) -> None:
    cur1 = client.post(BASE_URL, json=CURSO_PAYLOAD).json()
    cur2 = client.post(BASE_URL, json=CURSO_PAYLOAD_2).json()

    actualizado_payload = {
        "codigo_curso": cur1["codigo_curso"],
        "nombre_curso": "Desarrollo de Aplicaciones Web Avanzado",
        "creditos_curso": 5,
        "docente_curso": "Dr. Carlos Salazar",
    }
    res_ok = client.put(f"{BASE_URL}/{cur1['id']}", json=actualizado_payload)
    assert res_ok.status_code == 200
    assert (
        res_ok.json()["nombre_curso"]
        == "Desarrollo de Aplicaciones Web Avanzado"
    )
    assert res_ok.json()["creditos_curso"] == 5

    # Conflicto al intentar usar el código de otro curso
    res_conflicto = client.put(
        f"{BASE_URL}/{cur1['id']}",
        json={**actualizado_payload, "codigo_curso": cur2["codigo_curso"]},
    )
    assert res_conflicto.status_code == 409

    # Créditos inválidos -> 422
    res_422 = client.put(
        f"{BASE_URL}/{cur1['id']}",
        json={**actualizado_payload, "creditos_curso": -3},
    )
    assert res_422.status_code == 422

    # ID inexistente -> 404
    res_404 = client.put(f"{BASE_URL}/999", json=actualizado_payload)
    assert res_404.status_code == 404


def test_eliminar_curso_exitoso_y_no_encontrado(client: httpx.Client) -> None:
    creado = client.post(BASE_URL, json=CURSO_PAYLOAD).json()

    res_delete = client.delete(f"{BASE_URL}/{creado['id']}")
    assert res_delete.status_code == 204
    assert res_delete.content == b""

    res_get = client.get(f"{BASE_URL}/{creado['id']}")
    assert res_get.status_code == 404

    res_delete_404 = client.delete(f"{BASE_URL}/{creado['id']}")
    assert res_delete_404.status_code == 404
