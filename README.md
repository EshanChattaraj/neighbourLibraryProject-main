# Neighborhood Library Management System

## Overview
This project provides a monolithic-style library management service with:
- FastAPI backend
- SQLAlchemy + PostgreSQL persistence
- Alembic migrations
- React/Next.js frontend
- Docker Compose for local development

## Tech Stack
- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- React + Next.js + TypeScript
- Docker Compose

## Folder Structure
```text
backend/
  app/
    api/v1/
    core/
    db/
    models/
    repositories/
    services/
  alembic/
  tests/
  requirements.txt
  Dockerfile
frontend/
  app/
  package.json
  tsconfig.json
Dockerfile
```

## Getting Started

### Prerequisites
- Install Python 3.10 or newer.
- Install Node.js 16.x or newer.
- Install Git if you want to clone the repository.
- Optional: Docker Desktop if you want PostgreSQL / Docker Compose support.

### 1. Backend
This repository supports both a quick local SQLite backend and a PostgreSQL backend using Docker Compose.

#### Option A: PostgreSQL backend with Docker (recommended)
This is the recommended setup for evaluation, because the acceptance criteria require PostgreSQL as the data store.

On Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
```

On Windows CMD:

```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

On macOS / Linux:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Start the PostgreSQL database:

```powershell
docker compose up -d db
```

Update `backend\.env` to use PostgreSQL:

```text
DATABASE_URL=postgresql+psycopg://library_user:library_password@localhost:5432/library_db
```

Then start the backend server:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend should now be available at `http://127.0.0.1:8000`.

#### Option B: SQLite local development (quick start)
Use this option if you do not want to run PostgreSQL.

Follow the same steps above to create and activate the virtual environment, and then update `backend\.env` to:

```text
DATABASE_URL=sqlite:///./library.db
```

Then start the backend server with the same command:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Frontend
Run the frontend from the `frontend` folder and open it in the browser.

```powershell
cd frontend
npm install
npm run dev
```

Then open `http://localhost:3000` in your browser.

### 3. Swagger / API docs
When the backend is running, the FastAPI documentation is available at:

- `http://127.0.0.1:8000/docs`

Use this page to explore the API endpoints, test requests, and confirm that the backend is working.

### 4. Demo login and sample data
The frontend uses a demo librarian login flow with credentials:

- username: `EshanChattaraj`
- password: `DemoPass123!`

The UI also includes demo data loading for books, members, and borrowings.

### 5. Project features
This project implements:
- REST API for books, members, borrowings, and dashboard summaries.
- Book CRUD (`POST /api/v1/books`, `PUT /api/v1/books/{book_id}`, `DELETE /api/v1/books/{book_id}`).
- Member CRUD (`POST /api/v1/members`, `PUT /api/v1/members/{member_id}`, `DELETE /api/v1/members/{member_id}`).
- Borrow and return operations (`POST /api/v1/borrowings`, `POST /api/v1/borrowings/{borrowing_id}/return`).
- Listing borrowed books and overdue books.
- FastAPI Swagger UI at `/docs`.

### 6. Optional: full stack with Docker Compose
If Docker is installed, you can start both services together:

```powershell
docker compose up --build
```

If you use Docker Compose, the backend will run at `http://localhost:8000` and the frontend at `http://localhost:3000`.

### 7. Notes
- This project currently implements a REST API interface.
- PostgreSQL is available via Docker Compose; SQLite is provided for quick local testing.
- If you encounter version issues, make sure your shell matches the commands shown above.

## API Endpoints
- GET /health
- POST /api/v1/books
- GET /api/v1/books
- PUT /api/v1/books/{book_id}
- DELETE /api/v1/books/{book_id}
- POST /api/v1/books/{book_id}/cover
- POST /api/v1/members
- GET /api/v1/members
- PUT /api/v1/members/{member_id}
- DELETE /api/v1/members/{member_id}
- POST /api/v1/borrowings
- POST /api/v1/borrowings/{borrowing_id}/return
- GET /api/v1/borrowings/member/{member_id}
- POST /api/v1/borrowings/reserve
- GET /api/v1/borrowings/reservations/member/{member_id}

## Swagger
Open http://localhost:8000/docs
