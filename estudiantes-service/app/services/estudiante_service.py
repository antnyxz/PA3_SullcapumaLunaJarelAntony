from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.estudiante import Estudiante
from app.repositories.estudiante_repository import EstudianteRepository
from app.schemas.estudiante import EstudianteCreate, EstudianteUpdate


class EstudianteService:
    """Lógica de negocio para las operaciones CRUD de estudiantes."""

    @staticmethod
    def listar_estudiantes(
        db: Session, skip: int = 0, limit: int = 100
    ) -> list[Estudiante]:
        return EstudianteRepository.get_all(db, skip=skip, limit=limit)

    @staticmethod
    def obtener_estudiante(db: Session, estudiante_id: int) -> Estudiante:
        estudiante = EstudianteRepository.get_by_id(db, estudiante_id)
        if not estudiante:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estudiante con ID {estudiante_id} no encontrado.",
            )
        return estudiante

    @staticmethod
    def registrar_estudiante(
        db: Session, payload: EstudianteCreate
    ) -> Estudiante:
        if EstudianteRepository.get_by_codigo(db, payload.codigo):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe un estudiante registrado con el código '{payload.codigo}'.",
            )

        if EstudianteRepository.get_by_correo(db, str(payload.correo)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe un estudiante registrado con el correo '{payload.correo}'.",
            )

        nuevo_estudiante = Estudiante(
            codigo=payload.codigo,
            nombre=payload.nombre,
            apellido=payload.apellido,
            correo=str(payload.correo),
            carrera=payload.carrera,
        )
        return EstudianteRepository.create(db, nuevo_estudiante)

    @staticmethod
    def actualizar_estudiante(
        db: Session, estudiante_id: int, payload: EstudianteUpdate
    ) -> Estudiante:
        estudiante = EstudianteService.obtener_estudiante(db, estudiante_id)

        existente_codigo = EstudianteRepository.get_by_codigo(db, payload.codigo)
        if existente_codigo and existente_codigo.id != estudiante_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe otro estudiante registrado con el código '{payload.codigo}'.",
            )

        existente_correo = EstudianteRepository.get_by_correo(
            db, str(payload.correo)
        )
        if existente_correo and existente_correo.id != estudiante_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe otro estudiante registrado con el correo '{payload.correo}'.",
            )

        estudiante.codigo = payload.codigo
        estudiante.nombre = payload.nombre
        estudiante.apellido = payload.apellido
        estudiante.correo = str(payload.correo)
        estudiante.carrera = payload.carrera

        return EstudianteRepository.update(db, estudiante)

    @staticmethod
    def eliminar_estudiante(db: Session, estudiante_id: int) -> None:
        estudiante = EstudianteService.obtener_estudiante(db, estudiante_id)
        EstudianteRepository.delete(db, estudiante)
