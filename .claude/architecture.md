# Architecture

## Project Root Structure
```
bootcamp-finalproj-safehaven/
├── CLAUDE.md
├── .claude/
└── server/               ← all backend code lives here
    ├── main.py
    ├── alembic.ini
    ├── requirements.txt
    ├── migrations/
    ├── tests/
    │   ├── test_repository/
    │   ├── test_service/
    │   └── test_router/
    └── src/
        ├── app.py            ← FastAPI app, router registration, CORS
        ├── database.py       ← async engine + session maker
        ├── exceptions.py     ← custom domain exceptions
        ├── dependencies/
        │   └── auth.py       ← get_session, get_current_user, require_role
        ├── models/
        │   ├── base.py       ← BaseEntity (id, created_at, updated_at)
        │   ├── user_model.py
        │   └── shelter_model.py
        ├── repositories/
        │   ├── base_repository.py   ← Generic CRUD (get_by_id, get_all, create, update, delete)
        │   ├── user_repository.py
        │   └── shelter_repository.py
        ├── services/
        │   ├── auth_service.py
        │   ├── user_service.py
        │   └── shelter_service.py
        ├── routers/
        │   ├── auth_router.py
        │   ├── user_router.py
        │   └── shelter_router.py
        └── dto/
            ├── auth_dto.py
            ├── user_dto.py
            └── shelter_dto.py
```

## Layers — Responsibilities

### 1. Routers (`src/routers/`)
- Handle HTTP: define routes, status codes, response_model
- Parse and validate input via DTOs (Pydantic)
- Inject dependencies via `Depends`
- Call services — **no business logic here**
- Catch domain exceptions → raise HTTPException

### 2. Services (`src/services/`)
- All business logic lives here
- Ownership checks (e.g. "does this user own this shelter?")
- Raise custom domain exceptions (`exceptions.py`)
- Coordinate between repositories
- Handle transactions via session passed from router

### 3. Repositories (`src/repositories/`)
- **Only** SQLAlchemy queries — no logic
- Extend `BaseRepository[Model]` for generic CRUD
- Add custom queries as needed (filters, joins, pagination)

### 4. Models (`src/models/`)
- SQLAlchemy ORM definitions
- All inherit from `BaseEntity` (id as UUID string, timestamps)
- Enums defined here: `UserRole`, `ShelterStatus`

### 5. DTOs (`src/dto/`)
- Pydantic v2 schemas for request and response
- All input validated here — never trust raw dicts in services

### 6. Dependencies (`src/dependencies/auth.py`)
- `get_session()` — yields AsyncSession per request
- `get_current_user` — decodes JWT cookie → returns UUID
- `require_role(role)` — role guard → returns full User object

## Data Flow
```
Request
  → Router (validate DTO, inject deps)
  → Service (business logic, ownership, raises domain exceptions)
  → Repository (SQLAlchemy queries)
  → DB
  → Response (DTO)
```

## BaseRepository
Generic class `BaseRepository[T]` provides:
- `get_by_id(session, uuid)` → `T | None`
- `get_all(session)` → `list[T]`
- `create(session, obj)` → `T`
- `update(session, uuid, dict)` → `T | None`
- `delete(session, uuid)` → `bool`

Note: IDs are stored as `String(36)` in DB — always convert UUID to `str()` when querying.
