# Coding Rules

## Architecture Rules (non-negotiable)
- No business logic in routers — services only
- No DB access in services — repositories only
- No raw dicts passed between layers — always use DTOs or model objects
- Services raise domain exceptions (`exceptions.py`), routers catch and raise HTTPException
- Auth dependencies (`extract_user_id_from_jwt`, `require_role`) come from `src/dependencies/auth.py`

## Async
- Every function that touches DB must be `async def`
- No blocking calls (no `time.sleep`, no sync IO)
- Use `await session.flush()` inside transactions, not `commit()` directly unless in router/service boundary

## Naming
- `snake_case` — variables, functions, file names
- `PascalCase` — classes, DTOs
- `UPPER_CASE` — enum values
- Routers: `{entity}_router.py`, Services: `{entity}_service.py`, etc.

## Type Hints
- All function signatures must have full type hints
- Use `UUID` from `uuid` module (not str) in function signatures
- Use `Mapped[...]` for SQLAlchemy columns
- Return types on all public methods

## IDs / UUIDs
- Models store ID as `String(36)` in DB
- Always convert UUID → `str(id)` when querying
- Always convert str → `UUID(str)` when returning from repository
- `extract_user_id_from_jwt` returns `UUID` — use it directly

## Pydantic (v2)
- Use `model_config = ConfigDict(from_attributes=True)` for response DTOs
- Use `Field(...)` for required fields with constraints
- Never use `dict()` — use `.model_dump()`

## Testing
- Use `pytest` with `pytest-asyncio`
- Mock repositories in service tests
- Mock services in router tests
- Test file structure mirrors `src/` structure
- Cover: happy path, not found, permission denied, validation errors

## Security
- Never log or return `password_hash`
- Always check ownership before mutating a shelter
- Always check `is_blocked` — already handled by `extract_user_id_from_jwt`
- Never skip `require_role` on protected endpoints
