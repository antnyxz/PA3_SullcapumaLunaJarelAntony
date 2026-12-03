from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EstudianteBase(BaseModel):
    """Campos comunes y validaciones para la entidad Estudiante."""

    model_config = ConfigDict(str_strip_whitespace=True)

    codigo: str = Field(
        ...,
        min_length=1,
        max_length=50,
        examples=["EST001"],
        description="Código institucional único del estudiante",
    )
    nombre: str = Field(
        ...,
        min_length=1,
        max_length=100,
        examples=["Ana María"],
        description="Nombre del estudiante",
    )
    apellido: str = Field(
        ...,
        min_length=1,
        max_length=100,
        examples=["Pérez Gómez"],
        description="Apellido del estudiante",
    )
    correo: EmailStr = Field(
        ...,
        max_length=150,
        examples=["ana.perez@xyz.edu.pe"],
        description="Correo electrónico único y válido del estudiante",
    )
    carrera: str = Field(
        ...,
        min_length=1,
        max_length=150,
        examples=["Ingeniería de Sistemas"],
        description="Carrera profesional del estudiante",
    )

    @field_validator("correo")
    @classmethod
    def normalize_correo(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class EstudianteCreate(EstudianteBase):
    """Esquema de entrada para registrar un nuevo estudiante."""


class EstudianteUpdate(EstudianteBase):
    """Esquema de entrada para actualizar un estudiante existente."""


class EstudianteResponse(EstudianteBase):
    """Esquema de salida con el identificador persistido del estudiante."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    id: int = Field(
        ...,
        examples=[1],
        description="Identificador único autoincremental del estudiante",
    )
