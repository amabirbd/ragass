from app.core.config import settings
from langchain_community.vectorstores import Chroma

try:
    from langchain_ollama import OllamaEmbeddings
except ImportError:
    from langchain_community.embeddings import OllamaEmbeddings


def get_retriever(tenant_id: str):
    persist_dir = settings.chroma_tenant_dir(tenant_id)
    embeddings = OllamaEmbeddings(model=settings.LLM_EMBEDDING_MODEL)

    vectordb = Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings
    )

    return vectordb.as_retriever(search_kwargs={"k":3})


def similarity_search(tenant_id: str, query: str, limit: int = 3):
    persist_dir = settings.chroma_tenant_dir(tenant_id)
    embeddings = OllamaEmbeddings(model=settings.LLM_EMBEDDING_MODEL)
    vectordb = Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings
    )
    return vectordb.similarity_search_with_relevance_scores(query, k=limit)