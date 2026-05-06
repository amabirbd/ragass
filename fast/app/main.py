from fastapi import FastAPI, UploadFile, File, HTTPException, Request
import os
import shutil

from app.db.models.request import AskRequest
from app.db import base_models_imports
from app.core.config import settings
from app.middleware.tenant_middleware import TenantMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from app.api.routes import api_keys, auth, chat, documents, invites, search, tenants, usage, users

app = FastAPI()

# Add middleware
app.add_middleware(TenantMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth")
app.include_router(users.router)
app.include_router(tenants.router)
app.include_router(invites.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(chat.router)
app.include_router(usage.router)
app.include_router(api_keys.router)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_rag_chain(tenant_id: str):
    # Lazy import to avoid loading langchain if not needed
    from app.rag.retriever import get_retriever
    from app.rag.chain import build_rag_chain
    retriever = get_retriever(tenant_id)
    return build_rag_chain(retriever)

@app.post("/upload")
async def upload(request: Request, file: UploadFile = File(...)):
    from app.rag.ingest import ingest_pdf
    
    tenant_id = getattr(request.state, 'tenant_id', None)
    if not tenant_id:
        raise HTTPException(status_code=400, detail="X-Tenant-ID header required")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    ingest_pdf(file_path, tenant_id)

    return {"message": "Indexed successfully"}


@app.post("/ask")
async def ask(request: Request, payload: AskRequest):
    tenant_id = getattr(request.state, 'tenant_id', None)
    if not tenant_id:
        raise HTTPException(status_code=400, detail="X-Tenant-ID header required")

    try:
        rag_chain = get_rag_chain(tenant_id)
        async def generate():
            async for chunk in rag_chain.astream(payload.query):
                yield chunk
        return StreamingResponse(generate(), media_type="text/plain")
    except Exception as e:
        raise HTTPException(status_code=400, detail="No documents indexed or chain unavailable. Upload a document first.")