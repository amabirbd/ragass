# RAG SaaS Client

Simple React frontend for the FastAPI backend in `../fast`.

## Run

Start the backend from `../fast`:

```powershell
python -m uvicorn app.main:app --reload
```

Start the frontend from this `client` folder:

```powershell
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

The frontend calls `VITE_API_BASE_URL`, defaulting to `http://127.0.0.1:8000`.
