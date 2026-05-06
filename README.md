# RAG SaaS MVP Console

A fullstack multitenant RAG SaaS MVP for organization knowledge management. Users can create a workspace, upload documents or ingest URLs, search indexed knowledge, chat with a workspace-aware assistant, invite teammates, view usage, and save provider API keys.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Alembic, PostgreSQL
- **Frontend:** React + Vite
- **RAG:** LangChain, Chroma, Ollama
- **Local LLM:** Ollama chat model and embedding model
- **Vector Storage:** Persistent tenant-scoped Chroma directories

## Project Structure

```text
new_rag/
├── fast/                 # FastAPI backend
├── client/               # React frontend
├── chroma_db/            # Created by backend for persistent vector memory
└── images/               # README screenshots
```

## Prerequisites

Install these before running the project:

- **Python 3.11+**
- **Node.js 18+**
- **PostgreSQL**
- **Ollama**

Verify tools:

```powershell
python --version
node --version
npm --version
ollama --version
```

## 1. Start Ollama And Pull Models

Start Ollama:

```powershell
ollama serve
```

In another terminal, pull the default models used by the backend:

```powershell
ollama pull llama3:latest
ollama pull nomic-embed-text
```

Verify Ollama is reachable:

```powershell
curl http://localhost:11434/api/tags
```

## 2. Configure PostgreSQL

Create a PostgreSQL database, for example:

```sql
CREATE DATABASE rag_saas;
```

Create or update `fast/.env`:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/rag_saas
LLM_MODEL=llama3:latest
LLM_EMBEDDING_MODEL=nomic-embed-text
```

Replace `postgres`, `your_password`, and `rag_saas` with your local PostgreSQL values.

## 3. Install And Run Backend

From the backend folder:

```powershell
cd fast
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run database migrations:

```powershell
python -m alembic upgrade head
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## 4. Install And Run Frontend

Open a new terminal from the frontend folder:

```powershell
cd client
```

Install dependencies:

```powershell
npm install
```

Create or update `client/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL:

```text
http://127.0.0.1:5173
```

## 5. Local Development Checklist

Before using the app, make sure these are running:

- **PostgreSQL:** database is available
- **Ollama:** running on `localhost:11434`
- **Backend:** running on `http://127.0.0.1:8000`
- **Frontend:** running on `http://127.0.0.1:5173`

## How To Use The Application

### 1. Create A Workspace

Open the frontend and fill in the workspace signup form. This creates a tenant/workspace and signs in the owner user.

![Workspace signup](./images/Screenshot%202026-05-06%20115636.png)

### 2. Upload Workspace Knowledge

Upload supported document files or ingest a web URL. The backend parses the content, splits it into chunks, stores document metadata in PostgreSQL, and stores embeddings in Chroma.

Supported file types:

- **PDF**
- **DOCX**
- **TXT**
- **Markdown**
- **CSV**
- **JSON**
- **Web URLs**

![Knowledge upload](./images/Screenshot%202026-05-06%20115727.png)

You can also ingest technical documentation URLs and refresh the document list.

![URL ingestion](./images/Screenshot%202026-05-06%20120143.png)

### 3. Chat With The Workspace Assistant

The chat assistant is aware of the logged-in user and current organization workspace. For greetings, it responds naturally. For knowledge questions, it retrieves relevant chunks from the workspace documents and uses them as context.

![Workspace chat greeting](./images/Screenshot%202026-05-06%20115831.png)

### 4. Ask Questions About Uploaded Documents

Ask questions about uploaded files. The assistant answers using the indexed workspace documents and shows source references.

![Document Q&A](./images/Screenshot%202026-05-06%20120029.png)

### 5. Ask Questions About Ingested URLs

After ingesting a URL, the assistant can answer questions from that indexed web content too.

![URL Q&A](./images/Screenshot%202026-05-06%20120340.png)

### 6. Invite Users, View Usage, And Save API Keys

The frontend also includes sections for inviting teammates, viewing usage summary, and saving provider API keys.

![Admin sections](./images/Screenshot%202026-05-06%20120058.png)

## Persistence And Memory

Ollama itself does not store long-term memory. This app persists memory through:

- **PostgreSQL:** users, tenants, documents, chunks, conversations, usage
- **Chroma:** tenant-scoped vector embeddings

Vector memory is stored under:

```text
fast/chroma_db/{tenant_id}
```

To keep uploaded document memory across restarts:

- Use the same PostgreSQL database
- Log in to the same workspace/tenant
- Do not delete `fast/chroma_db`
- Make sure document indexing succeeds

## Common Issues

### Ollama Connection Refused

If upload or chat fails with connection errors to `localhost:11434`, start Ollama:

```powershell
ollama serve
```

Then verify models are installed:

```powershell
ollama list
```

### Duplicate Workspace Name

Workspace slugs are unique. If a workspace already exists, signup returns a clean conflict error. Use a different workspace name or log in.

### Frontend Cannot Reach Backend

Make sure `client/.env` contains:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Then restart the frontend dev server.

## Useful Commands

Backend:

```powershell
cd fast
.\venv\Scripts\activate
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Frontend:

```powershell
cd client
npm install
npm run dev
```

Build frontend:

```powershell
cd client
npm run build
```

Validate backend imports:

```powershell
cd fast
python -m compileall app
```

## API Overview

Main endpoint groups:

- `POST /auth/workspace-signup`
- `POST /auth/login`
- `POST /documents/upload`
- `POST /documents/url`
- `GET /documents/`
- `POST /search/`
- `POST /chat/`
- `GET /chat/conversations`
- `POST /invites/`
- `GET /usage/summary`
- `POST /api-keys/`

Open full API documentation at:

```text
http://127.0.0.1:8000/docs
```
