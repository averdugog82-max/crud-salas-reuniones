"""Router para endpoints de Salas (Rooms)"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.room_service import RoomService
from app.schemas.room import RoomCreate, RoomUpdate, RoomResponse, RoomListResponse

router = APIRouter(
    prefix="/api/v1/rooms",
    tags=["Rooms"],
    responses={404: {"description": "No encontrado"}},
)


@router.get("", response_model=RoomListResponse, status_code=status.HTTP_200_OK)
def get_all_rooms(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Obtener todas las salas con paginación.
    
    - **skip**: Número de registros a saltar (default: 0)
    - **limit**: Número de registros a retornar (default: 10, máximo: 100)
    """
    service = RoomService(db)
    rooms, total = service.get_all_rooms(skip=skip, limit=limit)
    
    return RoomListResponse(
        data=[RoomResponse.from_attributes(room) for room in rooms],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{room_id}", response_model=RoomResponse, status_code=status.HTTP_200_OK)
def get_room(room_id: str, db: Session = Depends(get_db)):
    """
    Obtener una sala específica por ID.
    
    - **room_id**: ID único de la sala (UUID)
    """
    service = RoomService(db)
    room = service.get_room(room_id)
    return RoomResponse.from_attributes(room)


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(room: RoomCreate, db: Session = Depends(get_db)):
    """
    Crear una nueva sala.
    
    - **nombre**: Nombre de la sala (único, máx 100 caracteres)
    - **capacidad**: Capacidad de personas (1-500)
    - **ubicacion**: Ubicación de la sala (máx 200 caracteres)
    - **disponible**: Estado de disponibilidad (opcional, default: true)
    """
    service = RoomService(db)
    created_room = service.create_room(
        nombre=room.nombre,
        capacidad=room.capacidad,
        ubicacion=room.ubicacion,
        disponible=room.disponible
    )
    return RoomResponse.from_attributes(created_room)


@router.put("/{room_id}", response_model=RoomResponse, status_code=status.HTTP_200_OK)
def update_room(
    room_id: str,
    room: RoomUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar una sala existente.
    
    - **room_id**: ID de la sala a actualizar
    - **nombre**: Nuevo nombre (opcional)
    - **capacidad**: Nueva capacidad (opcional)
    - **ubicacion**: Nueva ubicación (opcional)
    - **disponible**: Nuevo estado (opcional)
    """
    service = RoomService(db)
    updated_room = service.update_room(
        room_id=room_id,
        nombre=room.nombre,
        capacidad=room.capacidad,
        ubicacion=room.ubicacion,
        disponible=room.disponible
    )
    return RoomResponse.from_attributes(updated_room)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(room_id: str, db: Session = Depends(get_db)):
    """
    Eliminar una sala.
    
    - **room_id**: ID de la sala a eliminar
    """
    service = RoomService(db)
    service.delete_room(room_id)
    return None
