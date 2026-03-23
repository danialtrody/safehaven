# Architecture

## Project Root Structure
```
bootcamp-finalproj-safehaven/
├── CLAUDE.md
├── .claude/
│   ├── instructions.md
│   ├── context.md
│   ├── architecture.md
│   ├── rules.md
│   └── workflow.md
├── API.md
└── server/               ← all backend code lives here
    ├── main.py
    ├── .env
    ├── alembic.ini
    ├── requirements.txt
    ├── migrations/
    │   ├── env.py
    │   └── versions/
    │       └── aeac5d61bc6d_tables_created.py   ← creates users, shelters, categories, needs
    ├── tests/
    │   ├── test_repository/
    │   │   ├── test_base_repository.py
    │   │   ├── test_user_repository.py
    │   │   └── test_shelter_repository.py
    │   ├── test_service/
    │   │   ├── test_auth_service.py
    │   │   ├── test_user_service.py
    │   │   ├── test_shelter_service.py
    │   │   ├── test_category_service.py
    │   │   └── test_need_service.py
    │   └── test_router/
    │       ├── test_auth_router.py
    │       ├── test_user_router.py
    │       ├── test_shelter_router.py
    │       ├── test_category_router.py
    │       └── test_need_router.py
    └── src/
        ├── app.py            ← FastAPI app, router registration, CORS
        ├── database.py       ← async engine + session maker
        ├── exceptions.py     ← custom domain exceptions
        ├── dependencies/
        │   └── auth.py       ← get_session, extract_user_id_from_jwt, require_role
        ├── models/
        │   ├── base.py            ← BaseEntity (id, created_at, updated_at)
        │   ├── user_model.py      ← User, UserRole enum
        │   ├── shelter_model.py   ← Shelter, ShelterStatus enum
        │   ├── category_model.py  ← Category
        │   └── need_model.py      ← Need, NeedPriority enum (LOW|NORMAL|HIGH|CRITICAL)
        ├── repositories/
        │   ├── base_repository.py      ← Generic CRUD (get_by_id, get_all, create, update, delete)
        │   ├── user_repository.py      ← + get_by_phone_number, increment_no_show, update_profile, set_block_status
        │   ├── shelter_repository.py   ← + get_all_shelters (filters + pagination)
        │   ├── category_repository.py  ← + get_by_name
        │   └── need_repository.py      ← base CRUD only (no custom queries yet)
        ├── services/
        │   ├── auth_service.py      ← register, login
        │   ├── user_service.py      ← update_profile, set_block_status, record_no_show
        │   ├── shelter_service.py   ← create, get_all, get_by_id, update (delete missing)
        │   ├── category_service.py  ← create_category
        │   └── need_service.py      ← create_need (other CRUD missing)
        ├── routers/
        │   ├── auth_router.py      ← POST /auth/register, /login, /logout
        │   ├── user_router.py      ← PATCH /users/self, /{id}/block, /{id}/no-show
        │   ├── shelter_router.py   ← GET /shelters, GET /{id}, POST, PATCH /{id} (DELETE missing)
        │   ├── category_router.py  ← POST /categories (GET list missing)
        │   └── need_router.py      ← POST /shelters/{id}/needs (GET/PATCH/DELETE missing)
        └── dto/
            ├── auth_dto.py
            ├── user_dto.py
            ├── shelter_dto.py
            ├── category_dto.py    ← CreateCategoryRequestDTO, CategoryResponseDTO
            └── need_dto.py        ← CreateNeedRequestDTO, UpdateNeedRequestDTO, NeedResponseDTO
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
- Enums defined here: `UserRole`, `ShelterStatus`, `NeedPriority`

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
