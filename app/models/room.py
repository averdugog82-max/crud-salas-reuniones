"""Modelo ORM para Sala (Room)"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.database import Base


class Room(Base):
    """Modelo de datos para una Sala de Reuniones"""
    
    __tablename__ = "rooms"
    
    # Restricciones
    __table_args__ = (
        UniqueConstraint('nombre', name='uq_room_nombre'),
        Index('ix_room_nombre', 'nombre'),
        Index('ix_room_disponible', 'disponible'),
    )
    
    # Atributos
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    nombre = Column(String(100), nullable=False, unique=True)
    capacidad = Column(Integer, nullable=False)
    ubicacion = Column(String(200), nullable=False)
    disponible = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        return f"<Room(id={self.id}, nombre={self.nombre}, capacidad={self.capacidad})>"
    
    def to_dict(self) -> dict:
        """Convertir el modelo a diccionario"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "capacidad": self.capacidad,
            "ubicacion": self.ubicacion,
            "disponible": self.disponible,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
