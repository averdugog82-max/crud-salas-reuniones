"""Servicio para Sala (Room) con lógica de negocio"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.repositories.room_repository import RoomRepository
from app.models.room import Room
from app.exceptions import (
    RoomNotFoundError,
    RoomAlreadyExistsError,
    ValidationError,
    InvalidRoomDataError
)
from typing import List, Optional, Tuple


class RoomService:
    """Servicio para gestionar salas con validaciones de negocio"""
    
    def __init__(self, db: Session):
        """Inicializar servicio con sesión de BD"""
        self.repository = RoomRepository(db)
        self.db = db
    
    def create_room(self, nombre: str, capacidad: int, ubicacion: str, disponible: bool = True) -> Room:
        """Crear una nueva sala con validaciones"""
        
        # Validaciones
        if not nombre or nombre.strip() == "":
            raise ValidationError("El nombre es requerido y no puede estar vacío")
        
        if not ubicacion or ubicacion.strip() == "":
            raise ValidationError("La ubicación es requerida y no puede estar vacía")
        
        if not isinstance(capacidad, int) or capacidad < 1 or capacidad > 500:
            raise ValidationError("Capacidad debe ser un número entre 1 y 500")
        
        # Verificar si ya existe una sala con ese nombre
        existing_room = self.repository.get_by_name(nombre.strip())
        if existing_room:
            raise RoomAlreadyExistsError(nombre)
        
        # Crear sala
        try:
            room = self.repository.create(
                nombre=nombre.strip(),
                capacidad=capacidad,
                ubicacion=ubicacion.strip(),
                disponible=disponible
            )
            return room
        except IntegrityError as e:
            if "unique constraint" in str(e).lower():
                raise RoomAlreadyExistsError(nombre)
            raise InvalidRoomDataError("Error al crear la sala")
    
    def get_room(self, room_id: str) -> Room:
        """Obtener una sala por ID"""
        room = self.repository.get(room_id)
        if not room:
            raise RoomNotFoundError(room_id)
        return room
    
    def get_all_rooms(self, skip: int = 0, limit: int = 10) -> Tuple[List[Room], int]:
        """Obtener todas las salas con paginación"""
        
        # Validar parámetros
        if skip < 0:
            skip = 0
        if limit < 1 or limit > 100:
            limit = 10
        
        rooms, total = self.repository.get_all(skip=skip, limit=limit)
        return rooms, total
    
    def update_room(self, room_id: str, nombre: Optional[str] = None,
                   capacidad: Optional[int] = None, ubicacion: Optional[str] = None,
                   disponible: Optional[bool] = None) -> Room:
        """Actualizar una sala existente"""
        
        # Verificar que la sala existe
        room = self.repository.get(room_id)
        if not room:
            raise RoomNotFoundError(room_id)
        
        # Validaciones para campos proporcionados
        if nombre is not None:
            if not nombre or nombre.strip() == "":
                raise ValidationError("El nombre no puede estar vacío")
            
            # Verificar que no existe otra sala con ese nombre
            existing_room = self.repository.get_by_name(nombre.strip())
            if existing_room and existing_room.id != room_id:
                raise RoomAlreadyExistsError(nombre)
        
        if ubicacion is not None:
            if not ubicacion or ubicacion.strip() == "":
                raise ValidationError("La ubicación no puede estar vacía")
        
        if capacidad is not None:
            if not isinstance(capacidad, int) or capacidad < 1 or capacidad > 500:
                raise ValidationError("Capacidad debe ser un número entre 1 y 500")
        
        # Actualizar
        update_data = {}
        if nombre is not None:
            update_data['nombre'] = nombre.strip()
        if capacidad is not None:
            update_data['capacidad'] = capacidad
        if ubicacion is not None:
            update_data['ubicacion'] = ubicacion.strip()
        if disponible is not None:
            update_data['disponible'] = disponible
        
        try:
            room = self.repository.update(room_id, **update_data)
            return room
        except IntegrityError as e:
            if "unique constraint" in str(e).lower():
                raise RoomAlreadyExistsError(nombre or room.nombre)
            raise InvalidRoomDataError("Error al actualizar la sala")
    
    def delete_room(self, room_id: str) -> bool:
        """Eliminar una sala"""
        room = self.repository.get(room_id)
        if not room:
            raise RoomNotFoundError(room_id)
        
        return self.repository.delete(room_id)
