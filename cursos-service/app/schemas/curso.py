from pydantic import BaseModel, ConfigDict, Field


class CursoBase(BaseModel):
    """Campos comunes y validaciones para la entidad Curso."""

    model_config = ConfigDict(str_strip_whitespace=True)

    codigo_curso: str = Field(
        ...,
        min_length=1,
        max_length=50,
        examples=["CUR101"],
        description="Código académico único del curso",
    )
    nombre_curso: str = Field(
        ...,
        min_length=1,
        max_length=150,
        examples=["Arquitectura de Software"],
        description="Nombre oficial del curso",
    )
    creditos_curso: int = Field(
        ...,
        gt=0,
        examples=[4],
        description="Número de créditos académicos (entero mayor a 0)",
    )
    docente_curso: str = Field(
        ...,
        min_length=1,
        max_length=150,
        examples=["Dr. Roberto Mendoza"],
        description="Docente titular asignado al curso",
    )


class CursoCreate(CursoBase):
    """Esquema de entrada para registrar un nuevo curso."""


class CursoUpdate(CursoBase):
    """Esquema de entrada para actualizar un curso existente."""


class CursoResponse(CursoBase):
    """Esquema de salida con el identificador persistido del curso."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    id: int = Field(
        ...,
        examples=[1],
        description="Identificador único autoincremental del curso",
    )
