# Developer Workflow

## All commands run from `server/` directory
```bash
cd server
```

## Run the server
```bash
uvicorn src.app:app --reload
```

## Run tests
```bash
pytest tests/
# or a specific folder:
pytest tests/test_service/
pytest tests/test_repository/
pytest tests/test_router/
```

## Migrations (Alembic)
```bash
# After changing a model — generate migration:
alembic revision --autogenerate -m "describe what changed"

# Review the generated file in migrations/versions/ before applying!

# Apply migration:
alembic upgrade head

# Rollback one step:
alembic downgrade -1
```

## Add a New Endpoint
1. Define request/response DTOs in `src/dto/`
2. Add repository method if new DB query needed
3. Add business logic in service
4. Add route in router — inject deps, call service, handle exceptions
5. Add role guard (`require_role`) if needed
6. Write tests (service + router at minimum)

## Add a New Model
1. Create model in `src/models/` — extend `BaseEntity`
2. Import it in `src/database.py` so Alembic sees it
3. Run `alembic revision --autogenerate -m "add X table"`
4. Review migration file
5. Run `alembic upgrade head`

## Exception Handling Pattern
Services raise domain exceptions from `src/exceptions.py`.
Routers catch them and raise `HTTPException`:
```python
try:
    result = await service.do_something(...)
except ShelterNotFoundException:
    raise HTTPException(status_code=404, detail="Shelter not found")
except PermissionDeniedException:
    raise HTTPException(status_code=403, detail="Permission denied")
```

## Environment Setup
Create `server/.env`:
```
JWT_SECRET=your_secret_here
DATABASE_URL=mysql+aiomysql://user:password@localhost/safehaven
```
