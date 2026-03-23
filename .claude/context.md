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
- relationship: `manager` (many shelters → one manager), `needs` (one shelter → many needs)
- property: `address` → SimpleNamespace(street, city, zip_code)

### Category (`categories` table)
- `id` — UUID (stored as String(36))
- `name` — String(50), unique
- relationship: `needs` (one category → many needs)

### Need (`needs` table)
- `id` — UUID (stored as String(36))
- `title` — String(100)
- `description` — String(500)
- `category_id` — FK → categories.id
- `quantity_needed` — Integer
- `quantity_pledged` — Integer, default 0
- `current_quantity` — Integer
- `priority` — Enum: LOW | NORMAL | HIGH | CRITICAL
- `shelter_id` — FK → shelters.id
- relationship: `category`, `shelter`

## Implemented Features
- Authentication (JWT in HTTP-only cookies)
- Shelter CRUD with ownership validation (only the manager who created can edit/delete)
- Filtering + pagination on shelter list
- User blocking/unblocking (MANAGER only)
- No-show recording for citizens (MANAGER only, auto-blocks at 3)
- Profile management (CITIZEN and MANAGER)
- Category creation (MANAGER only)
- Need creation per shelter (MANAGER only, validates ownership + category)

## Missing / Not Yet Implemented
- `DELETE /shelters/{shelter_id}` — no delete endpoint or service method for shelters
- `GET /shelters/{shelter_id}/needs` — list all needs for a shelter
- `GET /shelters/{shelter_id}/needs/{need_id}` — get a single need
- `PATCH /shelters/{shelter_id}/needs/{need_id}` — update a need
- `DELETE /shelters/{shelter_id}/needs/{need_id}` — delete a need
- `GET /categories` — list all categories
- `NeedNotFoundException` — not yet in `exceptions.py`, needed for need CRUD

## Auth
- JWT payload: `{ sub: user_id, role, exp }`
- Token stored in HTTP-only cookie `access_token`
- `extract_user_id_from_jwt(request, repo)` dependency — decodes JWT, validates user exists and is not blocked, returns UUID
- `require_role(UserRole.MANAGER)` — role guard dependency, returns full User object
- Algorithm: HS256 (loaded from env `JWT_ALGORITHM`)
- Expiry: loaded from env `JWT_EXPIRE_MINUTES`

## Custom Exceptions (`src/exceptions.py`)
All custom exceptions are domain-level (not HTTP). Services raise these; routers catch and map to HTTP responses.
- `UserAlreadyExistsException`
- `UserNotFoundException`
- `UserBlockedException`
- `PermissionDeniedException`
- `InvalidRegistrationDataException`
- `ShelterNotFoundException`
- `CategoryAlreadyExistsException`
- `CategoryNotFoundException`
- ⚠️ `NeedNotFoundException` — NOT YET ADDED, add when implementing need CRUD

## Environment Variables
All loaded via `python-dotenv` from `server/.env`:
- `JWT_SECRET` — required
- `JWT_ALGORITHM` — e.g. HS256
- `JWT_EXPIRE_MINUTES` — token TTL
- `DB_NAME`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS` — MySQL connection (NOT a single DATABASE_URL)
