# SafeHaven

A shelter management platform for emergency situations — connecting citizens who want to help with shelters that need supplies.

Citizens can discover shelters, view what's needed, and pledge resources. Managers can post needs, review pledges, and manage their shelter.

---

## Tech Stack

**Frontend:** React 19 + TypeScript, Vite, Material UI, React Router v7, React Hook Form + Zod, Axios, Leaflet maps

**Backend:** Python 3.11, FastAPI, SQLAlchemy 2.0 (async), MySQL, Pydantic v2, Alembic, PyJWT + bcrypt, APScheduler

**External:** Twilio WhatsApp API (pledge & block notifications)

---

## Architecture

The backend follows a strict 4-layer architecture:

```
Request → Router → Service → Repository → Database
```

- **Routers** — HTTP only: parse requests, enforce auth, map exceptions to HTTP status codes
- **Services** — all business logic, own DB transactions (`async with session.begin()`)
- **Repositories** — SQLAlchemy queries only, no logic
- **Models** — SQLAlchemy ORM entities

Notifications (Twilio WhatsApp) fire **after** the transaction commits, so a Twilio failure never rolls back a DB write.

```
bootcamp-finalproj-safehaven/
├── package.json                          # Root scripts (runs both servers via concurrently)
├── client/
│   └── final-project-clientSide/
│       ├── index.html
│       ├── vite.config.ts
│       ├── tsconfig.json
│       ├── package.json
│       └── src/
│           ├── main.tsx                  # App entry point
│           ├── App.tsx                   # Root component & route definitions
│           ├── pages/                    # Route-level page components
│           ├── components/               # Reusable UI components
│           ├── api/                      # Axios API call modules
│           ├── context/                  # React context (auth state)
│           ├── hooks/                    # Custom React hooks
│           ├── schemas/                  # Zod validation schemas
│           └── types/                    # TypeScript type definitions
└── server/
    ├── main.py                           # Uvicorn entry point
    ├── requirements.txt
    ├── pytest.ini
    ├── alembic.ini
    ├── .env                              # Environment variables (not committed)
    ├── migrations/
    │   └── versions/                     # Alembic migration files
    ├── tests/
    │   ├── conftest.py                   # Shared fixtures
    │   ├── test_router/                  # Router-level tests
    │   ├── test_service/                 # Service-level tests
    │   ├── test_repository/              # Repository-level tests
    │   └── test_scheduler.py
    └── src/
        ├── app.py                        # FastAPI app, CORS, router registration, lifespan
        ├── database.py                   # Async engine & session maker
        ├── scheduler.py                  # APScheduler daily pledge expiry job
        ├── exceptions.py                 # Custom domain exceptions
        ├── dependencies/
        │   └── auth.py                   # JWT auth, role guards
        ├── models/                       # SQLAlchemy ORM models
        ├── repositories/                 # DB query layer
        ├── services/                     # Business logic layer
        ├── routers/                      # FastAPI route handlers
        └── dto/                          # Pydantic request/response schemas
```

---

## Setup

### Prerequisites
- Python 3.11+, Node.js 18+, MySQL 8+

### 1. Database
```sql
CREATE DATABASE safehaven;
```

### 2. Backend
```bash
cd server
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `server/.env`:
```env
JWT_SECRET=your_secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

DB_NAME=safehaven
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASS=your_password

# Optional — Twilio WhatsApp
# TWILIO_ACCOUNT_SID=ACxxxxxxxxx
# TWILIO_AUTH_TOKEN=your_token
# TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
```

Run migrations:
```bash
alembic upgrade head
```

### 3. Frontend
```bash
cd client/final-project-clientSide
npm install
```

---

## Running

**Both servers at once (recommended):**
```bash
# from project root
npm install
npm start
```

**Individually:**
```bash
# Backend — http://localhost:8000
cd server && uvicorn src.app:app --reload

# Frontend — http://localhost:5173
cd client/final-project-clientSide && npm run dev
```

API docs available at `http://localhost:8000/docs`

---

## Features

| Feature | Roles |
|---|---|
| Browse & filter shelters (city, status, wheelchair) | Public |
| Interactive shelter map | Public |
| Register & login via phone number | All |
| Pledge supplies to a shelter need with a deadline | Citizen |
| View & cancel own pledges | Citizen |
| Receive WhatsApp notifications on pledge events | Citizen |
| Create/update shelter, post supply needs | Manager |
| Approve, decline, or fulfill pledges | Manager |
| Block/unblock citizens (cancels their pledges) | Manager |
| View contributor statistics | Manager |
| Daily scheduler expires overdue pledges automatically | System |

---

## API Overview

### Auth
| Method | Path | Auth |
|---|---|---|
| POST | `/auth/register` | Public |
| POST | `/auth/login` | Public |
| POST | `/auth/logout` | Public |

### Shelters
| Method | Path | Auth |
|---|---|---|
| GET | `/shelters` | Public |
| GET | `/shelters/{id}` | Public |
| POST | `/shelters` | Manager |
| PATCH | `/shelters/{id}` | Manager (owner) |
| GET | `/shelters/self/pledged-shelters` | Citizen |

### Needs
| Method | Path | Auth |
|---|---|---|
| GET | `/shelters/{id}/needs` | Authenticated |
| POST | `/shelters/{id}/needs` | Manager (owner) |
| PATCH | `/shelters/{id}/needs/{need_id}` | Manager (owner) |
| DELETE | `/shelters/{id}/needs/{need_id}` | Manager (owner) |

### Pledges
| Method | Path | Auth |
|---|---|---|
| POST | `/shelters/{id}/needs/{need_id}/pledges` | Citizen |
| PATCH | `/shelters/{id}/needs/{need_id}/pledges/{pledge_id}/status` | Citizen or Manager |
| GET | `/shelters/{id}/pledges/self` | Citizen |
| GET | `/manager/shelters/{id}/pledges` | Manager (owner) |
| GET | `/manager/pledges/contributors` | Manager |

### Other
| Method | Path | Auth |
|---|---|---|
| PATCH | `/users/self` | Authenticated |
| PATCH | `/users/{id}/block` | Manager |
| GET | `/categories` | Authenticated |
| POST | `/categories` | Manager |

---

## Database Schema

```
users ──< shelters          (manager owns shelters)
shelters ──< needs          (needs belong to a shelter)
needs ──< pledges           (pledges target a need)
users ──< pledges           (citizens make pledges)
categories ──< needs        (needs are categorized)
shelters ──< shelter_blocks (per-shelter citizen block records)
```

**Key enums:**
- Shelter status: `OPEN | CLOSED | FULL`
- Need priority: `LOW | NORMAL | HIGH | CRITICAL`
- Pledge status: `ACTIVE | PENDING | CANCELLED | FULFILLED | DECLINED | EXPIRED`

---

## Running Tests

```bash
cd server
pytest tests/
```
