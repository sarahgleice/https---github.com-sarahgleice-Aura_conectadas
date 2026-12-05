"""Ponto de entrada FastAPI do IRA FLOW Studio API."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import IraFlowError
from app.core.logging import configure_logging
from app.core.storage import LocalStorageService
from app.database.session import SessionLocal, engine
from app.providers.registry import seed_default_providers

configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    storage = LocalStorageService(settings.resolved_storage_path())
    storage.ensure_base_structure()

    # Popula provedores apenas se o schema já estiver migrado
    inspector = inspect(engine)
    if "providers" in inspector.get_table_names():
        db = SessionLocal()
        try:
            seed_default_providers(db, settings)
        finally:
            db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Backend modular do estúdio audiovisual inteligente IRA FLOW (MVP 0.1).",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(IraFlowError)
    async def ira_flow_exception_handler(_request: Request, exc: IraFlowError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.message,
                "code": exc.code,
                "details": exc.details,
            },
        )

    app.include_router(api_router)
    return app


app = create_app()
