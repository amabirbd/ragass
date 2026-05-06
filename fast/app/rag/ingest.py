import csv
import json
from pathlib import Path
from bs4 import BeautifulSoup
import docx2txt
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
import requests
from app.core.config import settings

try:
    from langchain_ollama import OllamaEmbeddings
except ImportError:
    from langchain_community.embeddings import OllamaEmbeddings


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown", ".csv", ".json"}


def split_and_store(docs, tenant_id: str):
    splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    embeddings = OllamaEmbeddings(model=settings.LLM_EMBEDDING_MODEL)
    persist_dir = settings.chroma_tenant_dir(tenant_id)
    Chroma.from_documents(documents=chunks, embedding=embeddings, persist_directory=persist_dir)
    return chunks


def load_file_documents(file_path: str):
    path = Path(file_path)
    extension = path.suffix.lower()
    if extension == ".pdf":
        return PyPDFLoader(file_path).load()
    if extension == ".docx":
        text = docx2txt.process(file_path)
        return [Document(page_content=text, metadata={"source": path.name})]
    if extension in {".txt", ".md", ".markdown"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        return [Document(page_content=text, metadata={"source": path.name})]
    if extension == ".csv":
        rows = []
        with path.open("r", encoding="utf-8", errors="ignore", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                rows.append(" | ".join(f"{key}: {value}" for key, value in row.items()))
        return [Document(page_content="\n".join(rows), metadata={"source": path.name})]
    if extension == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
        text = json.dumps(data, ensure_ascii=False, indent=2)
        return [Document(page_content=text, metadata={"source": path.name})]
    raise ValueError("Unsupported file type")


def ingest_file(file_path: str, tenant_id: str):
    return split_and_store(load_file_documents(file_path), tenant_id)


def ingest_pdf(file_path: str, tenant_id: str):
    return ingest_file(file_path, tenant_id)


def ingest_url(url: str, tenant_id: str):
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for item in soup(["script", "style", "noscript"]):
        item.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text("\n", strip=True)
    docs = [Document(page_content=text, metadata={"source": url, "title": title})]
    return split_and_store(docs, tenant_id)
