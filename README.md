# AIRIQ – Air Quality Data Management Backend

A production-ready FastAPI backend for managing environmental air quality records with role-based access control, analytics APIs, and JWT authentication.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | SQLite (dev) / PostgreSQL (prod/Docker) |
| ORM | SQLAlchemy |
| Auth | JWT (python-jose + passlib bcrypt) |
| Validation | Pydantic v2 |
| API Docs | Swagger UI (auto) at `/docs` |
| Deployment | Docker + Docker Compose |

---

## Project Structure

```
airiq-backend/
├── app/
│   ├── main.py                 # App entry point, CORS, router registration
│   ├── database.py             # SQLAlchemy engine + session (SQLite / PostgreSQL)
│   ├── models/
│   │   ├── user.py             # Users table
│   │   └── record.py          # Air quality records table (with soft delete)
│   ├── schemas/
│   │   ├── user_schema.py     # Pydantic validation for users
│   │   ├── record_schema.py   # Pydantic validation for records (AQI 0–500)
│   │   └── auth_schema.py     # Login + token schemas
│   ├── routes/
│   │   ├── auth_routes.py     # POST /auth/register, /auth/login
│   │   ├── user_routes.py     # Admin-only user management
│   │   ├── record_routes.py   # CRUD + filtering + pagination
│   │   └── dashboard_routes.py # 5 analytics endpoints
│   ├── services/
│   │   └── analytics_service.py # AQI analytics logic
│   ├── middleware/
│   │   └── role_guard.py      # Role-based access control via FastAPI Depends
│   └── utils/
│       └── auth.py            # JWT + bcrypt utilities
├── tests/
│   └── test_api.py            # 20+ pytest tests (auth, RBAC, CRUD, dashboard)
├── seed.py                    # Seeds 3 users + 40 sample records
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Quick Start (Local – SQLite)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Seed the database
python seed.py

# 3. Start server
uvicorn app.main:app --reload

# 4. Open API docs
# http://localhost:8000/docs
```

---

## Quick Start (Docker – PostgreSQL)

```bash
docker-compose up --build
```

API available at http://localhost:8000/docs

---

## Default Users (after seeding)

| Role | Email | Password |
|---|---|---|
| admin | admin@airiq.com | Admin@123 |
| analyst | analyst@airiq.com | Analyst@123 |
| viewer | viewer@airiq.com | Viewer@123 |

---

## API Endpoints

### Authentication
```
POST /auth/register     # Register new user
POST /auth/login        # Login → JWT token
```

### User Management (Admin only)
```
GET    /users/          # List all users
GET    /users/{id}      # Get user by ID
PUT    /users/{id}      # Update role / status
DELETE /users/{id}      # Delete user
```

### Air Quality Records
```
GET    /records/                          # List (with filters + pagination)
GET    /records/{id}                      # Single record
POST   /records/           [analyst+]     # Create record
PUT    /records/{id}       [analyst+]     # Update record
DELETE /records/{id}       [admin only]   # Soft delete
```

**Filters:**
```
GET /records/?location=Bengaluru
GET /records/?pollutant=PM2.5
GET /records/?start_date=2024-01-01&end_date=2024-12-31
GET /records/?page=1&limit=20
```

### Dashboard Analytics (all authenticated users)
```
GET /dashboard/average-aqi
GET /dashboard/pollutant-distribution
GET /dashboard/location-summary
GET /dashboard/monthly-trend
GET /dashboard/category-distribution
```

---

## Role-Based Access Control

| Endpoint | Viewer | Analyst | Admin |
|---|---|---|---|
| GET /records | ✅ | ✅ | ✅ |
| POST /records | ❌ | ✅ | ✅ |
| PUT /records | ❌ | ✅ | ✅ |
| DELETE /records | ❌ | ❌ | ✅ |
| GET /dashboard/* | ✅ | ✅ | ✅ |
| GET /users | ❌ | ❌ | ✅ |
| PUT/DELETE /users | ❌ | ❌ | ✅ |

---

## AQI Category Mapping (CPCB India)

| AQI Range | Category |
|---|---|
| 0–50 | Good |
| 51–100 | Satisfactory |
| 101–200 | Moderate |
| 201–300 | Poor |
| 301–400 | Very Poor |
| 401–500 | Severe |

---

## Running Tests

```bash
pip install pytest httpx
pytest tests/ -v
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./airiq.db` | DB connection string |
| `SECRET_KEY` | (hardcoded dev key) | JWT signing secret |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime |
