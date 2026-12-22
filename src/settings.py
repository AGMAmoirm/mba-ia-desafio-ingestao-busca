import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted
from tenacity import retry, retry_if_exception_cause_type, stop_after_attempt, wait_fixed
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from sqlalchemy.pool import NullPool

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
PDF = ROOT / "document.pdf"
MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "models/gemini-embedding-001")


def esperar_cota(func):
    # O LangChain mantém a exceção original do Google como causa.
    return retry(
        retry=retry_if_exception_cause_type(ResourceExhausted),
        wait=wait_fixed(61),
        stop=stop_after_attempt(3),
        reraise=True,
    )(func)


class EmbeddingsBusca(GoogleGenerativeAIEmbeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vetores = []
        for inicio in range(0, len(texts), 12):
            vetores.extend(self._lote(texts[inicio:inicio + 12]))
        return vetores

    @esperar_cota
    def _lote(self, textos):
        return super().embed_documents(textos, task_type="RETRIEVAL_DOCUMENT")

    @esperar_cota
    def embed_query(self, text: str) -> list[float]:
        # A versão 2.1.9 usa RETRIEVAL_DOCUMENT ao omitir o tipo da consulta.
        return super().embed_query(text, task_type="RETRIEVAL_QUERY")


def collection_name(pdf=PDF, model=MODEL):
    version = hashlib.sha256(pdf.read_bytes()).hexdigest()
    return f"mba-04-02:{model}:{version}"


def open_store(embeddings=None, collection=None):
    if embeddings is None:
        require_key()
        embeddings = EmbeddingsBusca(model=MODEL)
    port = os.getenv("POSTGRES_PORT", "55432")
    url = os.getenv("DATABASE_URL", f"postgresql+psycopg://postgres:postgres@localhost:{port}/rag")
    return PGVector(
        embeddings=embeddings,
        collection_name=collection or collection_name(),
        connection=url,
        use_jsonb=True,
        engine_args={"poolclass": NullPool},
    )


def stored_ids(store):
    """IDs gravados na coleção do store (sem chamar o provedor de embeddings)."""
    with store._make_sync_session() as session:
        collection = store.get_collection(session)
        if collection is None:
            return set()
        rows = session.query(store.EmbeddingStore.id).filter(
            store.EmbeddingStore.collection_id == collection.uuid)
        return {row[0] for row in rows}


def count_chunks(store):
    return len(stored_ids(store))


def require_key():
    if not os.getenv("GOOGLE_API_KEY", "").strip():
        raise SystemExit("Preencha GOOGLE_API_KEY no .env e recrie o serviço cli se usar Docker.")
