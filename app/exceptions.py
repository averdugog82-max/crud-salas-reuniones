"""Excepciones personalizadas"""

from fastapi import HTTPException, status


class RoomNotFoundError(HTTPException):
    """Excepción cuando una sala no es encontrada"""
    
    def __init__(self, room_id: str = None):
        detail = f"Sala no encontrada" + (f" con ID {room_id}" if room_id else "")
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class RoomAlreadyExistsError(HTTPException):
    """Excepción cuando intenta crear una sala con nombre duplicado"""
    
    def __init__(self, nombre: str):
        detail = f"Ya existe una sala con el nombre '{nombre}'"
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


class InvalidRoomDataError(HTTPException):
    """Excepción para datos inválidos de sala"""
    
    def __init__(self, message: str):
        super().__init__(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=message)


class ValidationError(HTTPException):
    """Excepción para errores de validación"""
    
    def __init__(self, message: str):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
