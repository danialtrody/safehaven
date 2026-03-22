# Project Context — SafeHaven

## Domain
Shelter management system for emergency situations.
Backend only — FastAPI REST API consumed by a React frontend on port 3000.

## Roles
- `CITIZEN` — can browse shelters, manage own profile
- `MANAGER` — can create/update/delete shelters they own, can block/unblock citizens

## Core Entities

### User (`users` table)
- `id` — UUID (stored as String(36))
- `full_name` — String(50)
- `phone_number` — String(20), unique
- `password_hash` — String(128)
- `role` — Enum: CITIZEN | MANAGER
- `no_show_count` — Integer, default 0
- `is_blocked` — Boolean, default False
- relationship: `shelters` (one manager → many shelters)

### Shelter (`shelters` table)
- `id` — UUID (stored as String(36))
- `name` — String(100)
- `street`, `city`, `zip_code` — address fields
- `latitude`, `longitude` — Float
- `max_capacity` — Integer
- `status` — Enum: OPEN | CLOSED | FULL
- `is_wheelchair_accessible` — Boolean
- `contact_phone` — String(20)
- `pet_friendly` — Boolean
- `opening_hours` — String(100), nullable
- `manager_id` — FK → users.id
- relationship: `manager` (many shelters → one manager)
- property: `address` → SimpleNamespace(street, city, zip_code)

## Features
- Authentication (JWT in HTTP-only cookies)
- Shelter CRUD with ownership validation (only the manager who created can edit/delete)
- Filtering + pagination on shelter list
- User blocking/unblocking (MANAGER only)
- Profile management

## Auth
- JWT payload: `{ sub: user_id, role, exp }`
- Token stored in HTTP-only cookie `access_token`
- `extract_user_id_from_jwt` dependency — decodes JWT, validates user exists and is not blocked, returns UUID
- `require_role(UserRole.MANAGER)` — role guard dependency, returns full user object
- Algorithm: HS256, secret from env var `JWT_SECRET`

## Custom Exceptions (`src/exceptions.py`)
All custom exceptions are domain-level (not HTTP). Services raise these; routers catch and map to HTTP responses.
- `UserAlreadyExistsException`
- `UserNotFoundException`
- `UserBlockedException`
- `PermissionDeniedException`
- `InvalidRegistrationDataException`
- `ShelterNotFoundException`

## Environment Variables
- `JWT_SECRET` — required, raises RuntimeError on startup if missing
- `DATABASE_URL` — MySQL async connection string (aiomysql)
- Loaded via `python-dotenv` from `.env` in `server/`
