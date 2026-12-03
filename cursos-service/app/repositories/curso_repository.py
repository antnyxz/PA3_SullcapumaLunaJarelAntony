from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.curso import Curso


class CursoRepository:
    """Repositorio de persistencia para la entidad Curso."""

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[Curso]:
        stmt = select(Curso).order_by(Curso.id.asc()).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())

    @staticmethod
    def get_by_id(db: Session, curso_id: int) -> Curso | None:
        return db.get(Curso, curso_id)

    @staticmethod
    def get_by_codigo(db: Session, codigo_curso: str) -> Curso | None:
        stmt = select(Curso).where(Curso.codigo_curso == codigo_curso)
        return db.scalar(stmt)

    @staticmethod
    def create(db: Session, curso: Curso) -> Curso:
        db.add(curso)
        db.commit()
        db.refresh(curso)
        return curso

    @staticmethod
    def update(db: Session, curso: Curso) -> Curso:
        db.commit()
        db.refresh(curso)
        return curso

    @staticmethod
    def delete(db: Session, curso: Curso) -> None:
        db.delete(curso)
        db.commit()
