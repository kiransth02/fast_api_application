\# FastAPI Customer API

REST API for managing customers with related orders and payments. Built with FastAPI, SQLAlchemy, and PostgreSQL.

## Features
- CRUD endpoints for customers
- Nested orders and payments in customer responses
- PostgreSQL storage with SQLAlchemy 2.x ORM
- Structured logging to console and app.log

## Tech stack
- FastAPI, Pydantic v2
- SQLAlchemy 2.x
- PostgreSQL
- Docker and Docker Compose

## Project structure
- app/main.py - FastAPI app setup and startup hooks
- app/router/router.py - Customer routes
- app/crud.py - Database operations
- app/models/model.py - SQLAlchemy models
- app/schemas/schemas.py - Pydantic schemas
- app/db/database.py - Engine and session management
- app/config/settings.py - Environment settings
- app/sql/seed.sql - Schema and seed data

## Configuration
Create a .env file in the repository root with these variables:

```
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=customer_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
```

Notes:
- Docker Compose maps the database to host port 5433 by default.
- When running the API in Docker, POSTGRES_HOST and POSTGRES_PORT are set to db and 5432 automatically.

## Run with Docker
1) Create .env as shown above.
2) Build and start services:

```
docker compose up --build
```

3) Open the API docs at http://localhost:8000/docs

### Reset database (Docker)
The seed script runs only on first container initialization. To re-seed:

```
docker compose down -v
docker compose up --build
```

## Run locally
1) Create and activate a virtual environment:

```
python -m venv .venv
\.venv\Scripts\activate
```

2) Install dependencies:

```
pip install -r requirements.txt
```

3) Ensure PostgreSQL is running and load app/sql/seed.sql into your database.

4) Start the API:

```
uvicorn app.main:app --reload
```

## API endpoints
- GET /customers?skip=0&limit=10
- GET /customers/{customer_number}
- POST /customers
- PUT /customers/{customer_number}
- DELETE /customers/{customer_number}

Swagger UI is available at /docs and ReDoc at /redoc.

## Example requests
Create a customer:

```
curl -X POST http://localhost:8000/customers \
	-H "Content-Type: application/json" \
	-d "{\"customerName\":\"ACME\",\"contactLastName\":\"Smith\",\"contactFirstName\":\"Alex\",\"phone\":\"555-1234\",\"addressLine1\":\"123 Main St\",\"city\":\"Austin\",\"country\":\"USA\"}"
```

List customers:

```
curl http://localhost:8000/customers?skip=0&limit=10
```
