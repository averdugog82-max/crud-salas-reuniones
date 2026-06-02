"""Schemas Pydantic para Sala (Room)"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class RoomCreate(BaseModel):
    """Schema para crear una sala"""
    
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre de la sala")
    capacidad: int = Field(..., ge=1, le=500, description="Capacidad de personas")
    ubicacion: str = Field(..., min_length=1, max_length=200, description="Ubicación de la sala")
    disponible: bool = Field(default=True, description="Disponibilidad de la sala")
    
    @validator('nombre')
    def nombre_no_vacio(cls, v):
        """Validar que el nombre no sea solo espacios"""
        if not v or v.strip() == "":
            raise ValueError('El nombre no puede estar vacío ni contener solo espacios')
        return v.strip()
    
    @validator('ubicacion')
    def ubicacion_no_vacia(cls, v):
        """Validar que la ubicación no sea solo espacios"""
        if not v or v.strip() == "":
            raise ValueError('La ubicación no puede estar vacía')
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "nombre": "Sala A",
                "capacidad": 10,
                "ubicacion": "Piso 2",
                "disponible": True
            }
        }


class RoomUpdate(BaseModel):
    """Schema para actualizar una sala"""
    
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    capacidad: Optional[int] = Field(None, ge=1, le=500)
    ubicacion: Optional[str] = Field(None, min_length=1, max_length=200)
    disponible: Optional[bool] = None
    
    @validator('nombre', pre=True, always=True)
    def nombre_validator(cls, v):
        """Validar nombre si es proporcionado"""
        if v is not None and (not v or v.strip() == ""):
            raise ValueError('El nombre no puede estar vacío ni contener solo espacios')
        return v.strip() if v else None
    
    @validator('ubicacion', pre=True, always=True)
    def ubicacion_validator(cls, v):
        """Validar ubicación si es proporcionada"""
        if v is not None and (not v or v.strip() == ""):
            raise ValueError('La ubicación no puede estar vacía')
        return v.strip() if v else None
    
    class Config:
        json_schema_extra = {
            "example": {
                "nombre": "Sala A Actualizada",
                "capacidad": 15
            }
        }


class RoomResponse(BaseModel):
    """Schema para respuesta de una sala"""
    
    id: str
    nombre: str
    capacidad: int
    ubicacion: str
    disponible: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "nombre": "Sala A",
                "capacidad": 10,
                "ubicacion": "Piso 2",
                "disponible": True,
                "created_at": "2026-06-01T10:00:00",
                "updated_at": "2026-06-01T10:00:00"
            }
        }


class RoomListResponse(BaseModel):
    """Schema para respuesta de lista de salas"""
    
    data: List[RoomResponse]
    total: int
    skip: int
    limit: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "data": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "nombre": "Sala A",
                        "capacidad": 10,
                        "ubicacion": "Piso 2",
                        "disponible": True,
                        "created_at": "2026-06-01T10:00:00",
                        "updated_at": "2026-06-01T10:00:00"
                    }
                ],
                "total": 1,
                "skip": 0,
                "limit": 10
            }
        }
