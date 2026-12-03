from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Curso(Base):
    """Modelo ORM para la tabla 'cursos'."""

    __tablename__ = "cursos"
    __table_args__ = (
        CheckConstraint(
            "creditos_curso > 0",
            name="ck_cursos_creditos_positivos",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    codigo_curso: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    nombre_curso: Mapped[str] = mapped_column(String(150), nullable=False)
    creditos_curso: Mapped[int] = mapped_column(Integer, nullable=False)
    docente_curso: Mapped[str] = mapped_column(String(150), nullable=False)
