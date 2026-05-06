# Multitenant SaaS App with FastAPI

A simple multitenant SaaS application built with FastAPI, featuring user authentication, tenant isolation, and RAG (Retrieval-Augmented Generation) for document Q&A.

## Features

- **Multitenancy**: Tenant isolation via X-Tenant-ID header
- **Authentication**: JWT-based login/signup
- **User Management**: CRUD operations within tenants
- **Tenant Management**: Admin CRUD for tenants
- **RAG System**: Document upload and Q&A per tenant
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Migrations**: Alembic for schema management

## Setup

1. **Install Ollama Models**:
   I am using this specific models for local development and testing , you can change it later if you want. You can find more models in [Ollama Hub](https://ollama.ai/library).

   ```bash
   ollama pull llama3:latest
   ollama pull nomic-embed-text
   ```

2. **Install dependencies**:

   ```bash
   pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic python-dotenv pydantic-settings python-jose passlib[bcrypt] langchain langchain-community langchain-text-splitters
   ```

3. **Set up PostgreSQL database**:
   - Create a PostgreSQL database
   - Update `.env` with your DATABASE_URL

4. **Run migrations**:

   ```bash
   python -m alembic upgrade head
   ```

5. **Start the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Authentication

- `POST /auth/signup` - Sign up a user (requires X-Tenant-ID)
- `POST /auth/login` - Login (requires X-Tenant-ID)

### Users

- `POST /users/` - Create user (requires X-Tenant-ID and auth)
- `GET /users/` - List users in tenant (requires auth)
- `GET /users/me` - Get current user (requires auth)

### Tenants

- `POST /tenants/` - Create tenant
- `GET /tenants/` - List tenants
- `GET /tenants/{id}` - Get tenant
- `PUT /tenants/{id}` - Update tenant
- `DELETE /tenants/{id}` - Delete tenant

### RAG

- `POST /upload` - Upload PDF document (requires X-Tenant-ID)
- `POST /ask` - Ask question about documents (requires X-Tenant-ID)

## Usage

1. Create a tenant: `POST /tenants/` with `{"name": "Tenant1"}`
2. Sign up a user: `POST /auth/signup` with `X-Tenant-ID: <tenant-uuid>` and user data
3. Login: `POST /auth/login` with credentials
4. Use the access token in Authorization header for authenticated requests
5. Upload documents and ask questions within the tenant context

## Development

- Run tests: (add later)
- Create new migration: `python -m alembic revision --autogenerate -m "message"`
- Apply migrations: `python -m alembic upgrade head`
