from app.core.config import settings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

try:
    from langchain_ollama import OllamaLLM
except ImportError:
    from langchain_community.llms import Ollama as OllamaLLM


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


def build_rag_chain(retriever):
    llm = OllamaLLM(model=settings.LLM_MODEL)

    prompt = ChatPromptTemplate.from_template("""
You are an AI assistant. Answer the question using ONLY the context below.

Context:
{context}

Question:
{question}
""")

    rag_chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


def build_workspace_answer(question: str, context: str, user_name: str, workspace_name: str, has_context: bool) -> str:
    llm = OllamaLLM(model=settings.LLM_MODEL)
    prompt = ChatPromptTemplate.from_template("""
You are a helpful assistant for {user_name}, who is working in the "{workspace_name}" workspace.

Your job:
- Be friendly, concise, and useful.
- Use the workspace document context when it is relevant.
- If the user asks about uploaded documents and the answer is not in the context, say you could not find it in the uploaded workspace documents.
- Do not invent document facts.
- For greetings, introductions, or general help requests, respond naturally and explain that you can help answer questions using the workspace documents.

Workspace document context available: {has_context}

Context:
{context}

User message:
{question}
""")
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "question": question,
        "context": context,
        "user_name": user_name,
        "workspace_name": workspace_name,
        "has_context": "yes" if has_context else "no",
    })