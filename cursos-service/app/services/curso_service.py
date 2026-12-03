from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.curso import Curso
from app.repositories.curso_repository import CursoRepository
from app.schemas.curso import CursoCreate, CursoUpdate


class CursoService:
    """Lógica de negocio para las operaciones CRUD de cursos."""

    @staticmethod
    def listar_cursos(
        db: Session, skip: int = 0, limit: int = 100
    ) -> list[Curso]:
        return CursoRepository.get_all(db, skip=skip, limit=limit)

    @staticmethod
    def obtener_curso(db: Session, curso_id: int) -> Curso:
        curso = CursoRepository.get_by_id(db, curso_id)
        if not curso:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Curso con ID {curso_id} no encontrado.",
            )
        return curso

    @staticmethod
    def registrar_curso(db: Session, payload: CursoCreate) -> Curso:
        if CursoRepository.get_by_codigo(db, payload.codigo_curso):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Ya existe un curso registrado con el código "
                    f"'{payload.codigo_curso}'."
                ),
            )

        nuevo_curso = Curso(
            codigo_curso=payload.codigo_curso,
            nombre_curso=payload.nombre_curso,
            creditos_curso=payload.creditos_curso,
            docente_curso=payload.docente_curso,
        )
        return CursoRepository.create(db, nuevo_curso)

    @staticmethod
    def actualizar_curso(
        db: Session, curso_id: int, payload: CursoUpdate
    ) -> Curso:
        curso = CursoService.obtener_curso(db, curso_id)

        existente_codigo = CursoRepository.get_by_codigo(
            db, payload.codigo_curso
        )
        if existente_codigo and existente_codigo.id != curso_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Ya existe otro curso registrado con el código "
                    f"'{payload.codigo_curso}'."
                ),
            )

        curso.codigo_curso = payload.codigo_curso
        curso.nombre_curso = payload.nombre_curso
        curso.creditos_curso = payload.creditos_curso
        curso.docente_curso = payload.docente_curso

        return CursoRepository.update(db, curso)

    @staticmethod
    def eliminar_curso(db: Session, curso_id: int) -> None:
        curso = CursoService.obtener_curso(db, curso_id)
        CursoRepository.delete(db, curso)
