from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.curso import CursoCreate, CursoResponse, CursoUpdate
from app.services.curso_service import CursoService

router = APIRouter(prefix="/api/v1/cursos", tags=["Cursos"])


@router.post(
    "",
    response_model=CursoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo curso",
    responses={
        409: {"description": "Código de curso ya registrado"},
        422: {"description": "Error de validación en los datos enviados"},
    },
)
def crear_curso(
    payload: CursoCreate,
    db: Session = Depends(get_db),
) -> CursoResponse:
    return CursoService.registrar_curso(db, payload)


@router.get(
    "",
    response_model=list[CursoResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar todos los cursos",
)
def listar_cursos(
    skip: int = Query(default=0, ge=0, description="Registros a omitir"),
    limit: int = Query(
        default=100, ge=1, le=500, description="Cantidad máxima de registros"
    ),
    db: Session = Depends(get_db),
) -> list[CursoResponse]:
    return CursoService.listar_cursos(db, skip=skip, limit=limit)


@router.get(
    "/{id}",
    response_model=CursoResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar curso por ID",
    responses={
        404: {"description": "Curso no encontrado"},
    },
)
def obtener_curso(
    id: int = Path(..., gt=0, description="ID numérico del curso"),
    db: Session = Depends(get_db),
) -> CursoResponse:
    return CursoService.obtener_curso(db, id)


@router.put(
    "/{id}",
    response_model=CursoResponse,
    status_code=status.HTTP_200_OK,
    summary="Actualizar un curso existente",
    responses={
        404: {"description": "Curso no encontrado"},
        409: {"description": "Código de curso en conflicto con otro registro"},
        422: {"description": "Error de validación en los datos enviados"},
    },
)
def actualizar_curso(
    payload: CursoUpdate,
    id: int = Path(..., gt=0, description="ID numérico del curso"),
    db: Session = Depends(get_db),
) -> CursoResponse:
    return CursoService.actualizar_curso(db, id, payload)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Eliminar un curso",
    responses={
        404: {"description": "Curso no encontrado"},
    },
)
def eliminar_curso(
    id: int = Path(..., gt=0, description="ID numérico del curso"),
    db: Session = Depends(get_db),
) -> Response:
    CursoService.eliminar_curso(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
