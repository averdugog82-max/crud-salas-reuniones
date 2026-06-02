"""Aplicación principal FastAPI"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db, Base, engine
from app.routers.room_router import router as room_router
from app.models.room import Room  # Asegurar que los modelos se registren

# Inicializar tablas
Base.metadata.create_all(bind=engine)

# Crear aplicación
app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    description="API REST completo para gestionar salas de reuniones",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(room_router)


@app.get("/", tags=["Health"])
def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "message": "CRUD API REST - Sistema de Reservas de Salas",
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Endpoint de health check"""
    return {
        "status": "healthy",
        "message": "API operativo"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
