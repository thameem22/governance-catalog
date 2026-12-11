from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.routers import (
    access,
    assets,
    catalog,
    components,
    datasets,
    domains,
    health,
    mappings,
    products,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.dev_auth_enabled:
        logger.warning(
            "DEV_AUTH_ENABLED is true: requests run as the configured dev user. "
            "Disable before any shared/production deployment."
        )
    try:
        yield
    finally:
        from app.database import dispose_engine

        await dispose_engine()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Domain Data Catalog",
        description=(
            "Domain-owned catalog for data products, reference products, datasets, "
            "physical data assets, product components, and logical-to-physical mappings, "
            "with dataset access governance."
        ),
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.enable_openapi else None,
        redoc_url="/redoc" if settings.enable_openapi else None,
    )
    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    app.include_router(health.router)
    app.include_router(domains.router)
    app.include_router(products.router)
    app.include_router(datasets.router)
    app.include_router(assets.router)
    app.include_router(components.router)
    app.include_router(mappings.router)
    app.include_router(access.router)
    app.include_router(catalog.router)
    return app


app = create_app()
