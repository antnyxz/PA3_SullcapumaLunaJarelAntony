from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.estudiante import Estudiante


class EstudianteRepository:
    """Repositorio de persistencia para la entidad Estudiante."""

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[Estudiante]:
        stmt = (
            select(Estudiante)
            .order_by(Estudiante.id.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def get_by_id(db: Session, estudiante_id: int) -> Estudiante | None:
        return db.get(Estudiante, estudiante_id)

    @staticmethod
    def get_by_codigo(db: Session, codigo: str) -> Estudiante | None:
        stmt = select(Estudiante).where(Estudiante.codigo == codigo)
        return db.scalar(stmt)

    @staticmethod
    def get_by_correo(db: Session, correo: str) -> Estudiante | None:
        stmt = select(Estudiante).where(Estudiante.correo == correo)
        return db.scalar(stmt)

    @staticmethod
    def create(db: Session, estudiante: Estudiante) -> Estudiante:
        db.add(estudiante)
        db.commit()
        db.refresh(estudiante)
        return estudiante

    @staticmethod
    def update(db: Session, estudiante: Estudiante) -> Estudiante:
        db.commit()
        db.refresh(estudiante)
        return estudiante

    @staticmethod
    def delete(db: Session, estudiante: Estudiante) -> None:
        db.delete(estudiante)
        db.commit()
