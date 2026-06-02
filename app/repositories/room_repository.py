"""Repositorio para Sala (Room)"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.room import Room
from typing import List, Optional
from datetime import datetime


class RoomRepository:
    """Repositorio para operaciones CRUD de salas en la base de datos"""
    
    def __init__(self, db: Session):
        """Inicializar repositorio con sesión de BD"""
        self.db = db
    
    def create(self, nombre: str, capacidad: int, ubicacion: str, disponible: bool = True) -> Room:
        """Crear una nueva sala en la base de datos"""
        room = Room(
            nombre=nombre,
            capacidad=capacidad,
            ubicacion=ubicacion,
            disponible=disponible
        )
        self.db.add(room)
        try:
            self.db.commit()
            self.db.refresh(room)
            return room
        except IntegrityError:
            self.db.rollback()
            raise
    
    def get(self, room_id: str) -> Optional[Room]:
        """Obtener una sala por ID"""
        return self.db.query(Room).filter(Room.id == room_id).first()
    
    def get_all(self, skip: int = 0, limit: int = 10) -> tuple[List[Room], int]:
        """Obtener todas las salas con paginación"""
        # Validar límite
        if limit > 100:
            limit = 100
        
        # Contar total
        total = self.db.query(Room).count()
        
        # Obtener registros
        rooms = self.db.query(Room).offset(skip).limit(limit).all()
        
        return rooms, total
    
    def get_by_name(self, nombre: str) -> Optional[Room]:
        """Obtener una sala por nombre"""
        return self.db.query(Room).filter(Room.nombre == nombre).first()
    
    def update(self, room_id: str, **kwargs) -> Optional[Room]:
        """Actualizar una sala existente"""
        room = self.get(room_id)
        if not room:
            return None
        
        # Campos permitidos
        allowed_fields = {'nombre', 'capacidad', 'ubicacion', 'disponible'}
        
        # Actualizar solo campos permitidos
        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                setattr(room, key, value)
        
        # Actualizar timestamp
        room.updated_at = datetime.utcnow()
        
        try:
            self.db.commit()
            self.db.refresh(room)
            return room
        except IntegrityError:
            self.db.rollback()
            raise
    
    def delete(self, room_id: str) -> bool:
        """Eliminar una sala"""
        room = self.get(room_id)
        if not room:
            return False
        
        self.db.delete(room)
        self.db.commit()
        return True
