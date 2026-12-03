from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.estudiante import (
    EstudianteCreate,
    EstudianteResponse,
    EstudianteUpdate,
)
from app.services.estudiante_service import EstudianteService

router = APIRouter(prefix="/api/v1/estudiantes", tags=["Estudiantes"])


@router.post(
    "",
    response_model=EstudianteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo estudiante",
    responses={
        409: {"description": "Código o correo electrónico ya registrado"},
        422: {"description": "Error de validación en los datos enviados"},
    },
)
def crear_estudiante(
    payload: EstudianteCreate,
    db: Session = Depends(get_db),
) -> EstudianteResponse:
    return EstudianteService.registrar_estudiante(db, payload)


@router.get(
    "",
    response_model=list[EstudianteResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar todos los estudiantes",
)
def listar_estudiantes(
    skip: int = Query(default=0, ge=0, description="Registros a omitir"),
    limit: int = Query(
        default=100, ge=1, le=500, description="Cantidad máxima de registros"
    ),
    db: Session = Depends(get_db),
) -> list[EstudianteResponse]:
    return EstudianteService.listar_estudiantes(db, skip=skip, limit=limit)


@router.get(
    "/{id}",
    response_model=EstudianteResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar estudiante por ID",
    responses={
        404: {"description": "Estudiante no encontrado"},
    },
)
def obtener_estudiante(
    id: int = Path(..., gt=0, description="ID numérico del estudiante"),
    db: Session = Depends(get_db),
) -> EstudianteResponse:
    return EstudianteService.obtener_estudiante(db, id)


@router.put(
    "/{id}",
    response_model=EstudianteResponse,
    status_code=status.HTTP_200_OK,
    summary="Actualizar un estudiante existente",
    responses={
        404: {"description": "Estudiante no encontrado"},
        409: {"description": "Código o correo en conflicto con otro registro"},
        422: {"description": "Error de validación en los datos enviados"},
    },
)
def actualizar_estudiante(
    payload: EstudianteUpdate,
    id: int = Path(..., gt=0, description="ID numérico del estudiante"),
    db: Session = Depends(get_db),
) -> EstudianteResponse:
    return EstudianteService.actualizar_estudiante(db, id, payload)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Eliminar un estudiante",
    responses={
        404: {"description": "Estudiante no encontrado"},
    },
)
def eliminar_estudiante(
    id: int = Path(..., gt=0, description="ID numérico del estudiante"),
    db: Session = Depends(get_db),
) -> Response:
    EstudianteService.eliminar_estudiante(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
