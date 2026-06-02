# ESPECIFICACIÓN EJECUTABLE: CRUD API REST - SALAS DE REUNIONES

## Contexto
Desarrollar un CRUD completo para un sistema de reservas de salas de reuniones.
Framework: FastAPI
ORM: SQLAlchemy
Base de datos: PostgreSQL (simulable con SQLite para pruebas)
Patrón: Repository-Service-Controller

## Entidad: Sala (Room)

### Atributos
- `id`: UUID (clave primaria, generado automáticamente)
- `nombre`: String (requerido, máx 100 caracteres, único)
- `capacidad`: Integer (requerido, mínimo 1, máximo 500)
- `ubicacion`: String (requerido, máx 200 caracteres)
- `disponible`: Boolean (requerido, por defecto True)
- `created_at`: DateTime (automático, al crear registro)
- `updated_at`: DateTime (automático, se actualiza en cada cambio)

### Validaciones
- El nombre no puede estar vacío ni contener solo espacios
- La capacidad debe ser un número positivo entre 1 y 500
- La ubicación no puede estar vacía
- No se pueden tener dos salas con el mismo nombre

## Endpoints HTTP

### 1. GET /api/v1/rooms
**Descripción**: Obtener todas las salas
**Parámetros**: 
  - `skip` (query, opcional): número de registros a saltar (default 0)
  - `limit` (query, opcional): número de registros a retornar (default 10, máximo 100)
**Respuesta exitosa**: 200 OK
**Respuestas de error**: Ninguna esperada en este endpoint

### 2. GET /api/v1/rooms/{room_id}
**Descripción**: Obtener una sala por ID
**Parámetros de ruta**: `room_id` (UUID)
**Respuesta exitosa**: 200 OK (objeto Sala completo)
**Respuestas de error**:
  - 404 Not Found: "Sala no encontrada"

### 3. POST /api/v1/rooms
**Descripción**: Crear una nueva sala
**Respuesta exitosa**: 201 Created (objeto Sala completo con ID generado)
**Respuestas de error**:
  - 400 Bad Request: "El nombre es requerido", "Capacidad debe estar entre 1 y 500", "Ubicación no puede estar vacía"
  - 409 Conflict: "Ya existe una sala con ese nombre"
  - 422 Unprocessable Entity: "Datos inválidos"

### 4. PUT /api/v1/rooms/{room_id}
**Descripción**: Actualizar una sala existente
**Respuesta exitosa**: 200 OK (objeto Sala actualizado)
**Respuestas de error**:
  - 404 Not Found: "Sala no encontrada"
  - 400 Bad Request: (mismo que POST)
  - 409 Conflict: "Ya existe una sala con ese nombre"

### 5. DELETE /api/v1/rooms/{room_id}
**Descripción**: Eliminar una sala
**Respuesta exitosa**: 204 No Content
**Respuestas de error**:
  - 404 Not Found: "Sala no encontrada"

## Patrón de arquitectura: Repository-Service-Controller

- **Repository**: Acceso a datos (CRUD a base de datos). Métodos: `create()`, `get()`, `get_all()`, `update()`, `delete()`, `get_by_name()`.
- **Service**: Lógica de negocio y validaciones. Reutiliza métodos del repositorio. Métodos: mismos nombres que Repository pero con validaciones adicionales.
- **Controller/Router**: Endpoints HTTP. Recibe requests, delega al Service, retorna respuestas con códigos HTTP correctos.

## Criterios de aceptación (Gherkin)

```gherkin
Feature: CRUD de Salas de Reuniones

Scenario: Crear una sala válida
  Given No existe una sala con nombre "Sala Nueva"
  When Envío una solicitud POST a /api/v1/rooms con nombre "Sala Nueva", capacidad 15, ubicacion "Piso 1"
  Then Recibo respuesta 201 Created
  And El objeto retornado contiene un id único
  And El campo "nombre" es "Sala Nueva"
  And El campo "capacidad" es 15

Scenario: Crear sala con nombre duplicado
  Given Existe una sala con nombre "Sala A"
  When Envío una solicitud POST a /api/v1/rooms con nombre "Sala A"
  Then Recibo respuesta 409 Conflict
  And El mensaje de error contiene "Ya existe"

Scenario: Crear sala con capacidad inválida
  Given Inicio una solicitud POST a /api/v1/rooms
  When El campo "capacidad" es 0
  Then Recibo respuesta 422 Unprocessable Entity
  And El mensaje de error menciona "capacidad"

Scenario: Obtener todas las salas con paginación
  Given Existen 25 salas en la base de datos
  When Envío GET a /api/v1/rooms?skip=0&limit=10
  Then Recibo respuesta 200 OK
  And El array "data" contiene 10 elementos
  And El campo "total" es 25

Scenario: Actualizar una sala existente
  Given Existe una sala con id {room_id} y nombre "Sala Antigua"
  When Envío PUT a /api/v1/rooms/{room_id} con nombre "Sala Nueva"
  Then Recibo respuesta 200 OK
  And El campo "nombre" es "Sala Nueva"
  And El campo "updated_at" es más reciente que "created_at"

Scenario: Eliminar una sala
  Given Existe una sala con id {room_id}
  When Envío DELETE a /api/v1/rooms/{room_id}
  Then Recibo respuesta 204 No Content
  And No es posible recuperar la sala con GET

Scenario: Obtener sala inexistente
  Given No existe una sala con id "invalid-id"
  When Envío GET a /api/v1/rooms/invalid-id
  Then Recibo respuesta 404 Not Found
```
