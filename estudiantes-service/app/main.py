from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api.v1.estudiantes import router as estudiantes_router
from app.core.config import settings
from app.db.database import init_db


def create_app(init_db_on_startup: bool = True) -> FastAPI:
    """Factoría de la aplicación FastAPI para facilitar ejecución y pruebas."""

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if init_db_on_startup:
            init_db()
        yield

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API RESTful independiente para la gestión integral de estudiantes "
            "en la Plataforma Web de la Universidad Tecnológica XYZ."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errores = [
            {
                "campo": ".".join(str(loc) for loc in err.get("loc", [])),
                "mensaje": err.get("msg", "Valor inválido"),
                "tipo": err.get("type", "validation_error"),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": "Error de validación en los datos enviados.",
                "errors": errores,
            },
        )

    @application.exception_handler(IntegrityError)
    async def integrity_exception_handler(
        _: Request, __: IntegrityError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": (
                    "Conflicto de integridad en la base de datos: el registro "
                    "duplica un valor único o incumple una restricción."
                )
            },
        )

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(
        _: Request, __: Exception
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Error interno inesperado en el servidor."},
        )

    @application.get("/", tags=["Sistema"], summary="Información del microservicio")
    def root() -> dict[str, str]:
        return {
            "service": "estudiantes-service",
            "version": settings.app_version,
            "docs": "/docs",
            "health": "/health",
        }

    @application.get("/health", tags=["Sistema"], summary="Estado de salud")
    def health_check() -> dict[str, str]:
        return {"status": "ok", "service": "estudiantes-service"}

    application.include_router(estudiantes_router)
    return application


app = create_app()
