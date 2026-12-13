# Real Estate CRM Backend

A RESTful Real Estate Customer Relationship Management (CRM) backend built with **FastAPI, PostgreSQL, and SQLAlchemy**.

The system provides APIs for managing real estate agents, customers, leads, and properties, with JWT-based authentication and automated testing.

## Features

- Agent Management
- Customer Management
- Lead Management
- Property Management
- JWT Authentication
- Secure Password Hashing with Argon2
- Pydantic Request Validation
- Centralized Exception Handling
- Database Transaction Management
- SQLAlchemy ORM
- Alembic Database Migrations
- Automated API Tests
- Protected API Endpoints

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| FastAPI | REST API Framework |
| PostgreSQL | Relational Database |
| SQLAlchemy | ORM |
| Alembic | Database Migrations |
| Pydantic | Data Validation |
| PyJWT | JWT Authentication |
| pwdlib / Argon2 | Password Hashing |
| pytest | Automated Testing |

## Project Structure

```text
app/
├── agent/
├── auth/
├── customer/
├── lead/
├── properties/
├── config.py
├── database.py
├── dependencies.py
├── db_transactions.py
├── exception_handlers.py
└── main.py

tests/
alembic/
.env.example
.gitignore
README.md
requirements.txt
```

## Installation

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_PROJECT_FOLDER
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example`.

Configure your PostgreSQL database credentials and JWT settings.

Never commit your actual `.env` file or production secrets.

### 5. Run Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Application

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

After starting the server:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Running Tests

Configure a separate test database named:

```text
real_estate_test_db
```

Run the test suite:

```bash
python -m pytest tests -q
```

The backend test suite has passed **181 tests** during development.

## Authentication

The application uses:

- JWT access tokens
- Argon2 password hashing
- Protected API endpoints
- Token expiration

## Project Roadmap

- [x] Database & Relationships
- [x] CRUD APIs
- [x] Validation & Error Handling
- [x] JWT Authentication
- [x] Automated Backend Tests
- [ ] React Frontend
- [ ] Admin Dashboard
- [ ] Frontend/Backend Integration
- [ ] Deployment

## License

Portfolio project.