"""Configuración de la base de datos"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config import settings

# Crear engine
engine = create_engine(
    settings.database_url,
    echo=settings.sqlalchemy_echo,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
)

# Crear session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para los modelos
Base = declarative_base()


def get_db() -> Session:
    """Dependencia para obtener sesión de BD en endpoints"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Inicializar tablas en la base de datos"""
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas/sincronizadas en la base de datos")
