"""Tests para CRUD de Salas"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models.room import Room

# Configurar BD de prueba
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_crud.db"
engine = create_engine(
    SQLALCHEM_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override para usar BD de prueba"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """Limpiar BD antes de cada test"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


class TestRoomCRUD:
    """Tests para operaciones CRUD de salas"""
    
    def test_create_room_valid(self):
        """Scenario: Crear una sala válida"""
        response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala Nueva",
                "capacidad": 15,
                "ubicacion": "Piso 1",
                "disponible": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["nombre"] == "Sala Nueva"
        assert data["capacidad"] == 15
        assert data["ubicacion"] == "Piso 1"
        assert data["disponible"] is True
        assert "id" in data
    
    def test_create_room_duplicate_name(self):
        """Scenario: Crear sala con nombre duplicado"""
        # Crear primera sala
        client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala A",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        
        # Intentar crear segunda sala con mismo nombre
        response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala A",
                "capacidad": 20,
                "ubicacion": "Piso 2",
            }
        )
        
        assert response.status_code == 409
        assert "Ya existe" in response.json()["detail"]
    
    def test_create_room_invalid_capacity(self):
        """Scenario: Crear sala con capacidad inválida"""
        response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala Invalid",
                "capacidad": 0,
                "ubicacion": "Piso 1",
            }
        )
        
        assert response.status_code == 422
    
    def test_create_room_empty_name(self):
        """Scenario: Crear sala con nombre vacío"""
        response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "   ",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        
        assert response.status_code == 422
    
    def test_get_all_rooms_pagination(self):
        """Scenario: Obtener todas las salas con paginación"""
        # Crear 3 salas
        for i in range(3):
            client.post(
                "/api/v1/rooms",
                json={
                    "nombre": f"Sala {i}",
                    "capacidad": 10 + i,
                    "ubicacion": f"Piso {i}",
                }
            )
        
        # Obtener con limite 2
        response = client.get("/api/v1/rooms?skip=0&limit=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["total"] == 3
        assert data["skip"] == 0
        assert data["limit"] == 2
    
    def test_get_room_by_id(self):
        """Scenario: Obtener una sala por ID"""
        # Crear sala
        create_response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala Test",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        room_id = create_response.json()["id"]
        
        # Obtener sala
        response = client.get(f"/api/v1/rooms/{room_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == room_id
        assert data["nombre"] == "Sala Test"
    
    def test_get_room_not_found(self):
        """Scenario: Obtener sala inexistente"""
        response = client.get("/api/v1/rooms/invalid-id")
        
        assert response.status_code == 404
    
    def test_update_room(self):
        """Scenario: Actualizar una sala existente"""
        # Crear sala
        create_response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala Antigua",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        room_id = create_response.json()["id"]
        created_at = create_response.json()["created_at"]
        
        # Actualizar sala
        response = client.put(
            f"/api/v1/rooms/{room_id}",
            json={
                "nombre": "Sala Nueva",
                "capacidad": 20,
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Sala Nueva"
        assert data["capacidad"] == 20
        assert data["updated_at"] >= created_at
    
    def test_update_room_duplicate_name(self):
        """Scenario: Actualizar sala con nombre duplicado"""
        # Crear dos salas
        client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala 1",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        
        create_response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala 2",
                "capacidad": 10,
                "ubicacion": "Piso 2",
            }
        )
        room_id = create_response.json()["id"]
        
        # Intentar actualizar Sala 2 con nombre de Sala 1
        response = client.put(
            f"/api/v1/rooms/{room_id}",
            json={"nombre": "Sala 1"}
        )
        
        assert response.status_code == 409
    
    def test_delete_room(self):
        """Scenario: Eliminar una sala"""
        # Crear sala
        create_response = client.post(
            "/api/v1/rooms",
            json={
                "nombre": "Sala a Eliminar",
                "capacidad": 10,
                "ubicacion": "Piso 1",
            }
        )
        room_id = create_response.json()["id"]
        
        # Eliminar sala
        response = client.delete(f"/api/v1/rooms/{room_id}")
        assert response.status_code == 204
        
        # Verificar que no existe
        get_response = client.get(f"/api/v1/rooms/{room_id}")
        assert get_response.status_code == 404
    
    def test_delete_room_not_found(self):
        """Scenario: Eliminar sala inexistente"""
        response = client.delete("/api/v1/rooms/invalid-id")
        assert response.status_code == 404
