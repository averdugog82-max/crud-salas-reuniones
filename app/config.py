"""Configuración de la aplicación"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuración global de la aplicación"""
    
    # Database
    database_url: str = "sqlite:///./test.db"
    sqlalchemy_echo: bool = True
    
    # Application
    app_title: str = "CRUD API REST - Salas de Reuniones"
    app_version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
