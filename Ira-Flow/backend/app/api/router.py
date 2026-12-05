"""Roteador agregado da API v1."""

from fastapi import APIRouter

from app.api.routes import bible, generations, projects, scenes, scripts, system

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(system.router)
api_router.include_router(projects.router)
api_router.include_router(scripts.router)
api_router.include_router(scenes.router)
api_router.include_router(bible.router)
api_router.include_router(generations.router)
