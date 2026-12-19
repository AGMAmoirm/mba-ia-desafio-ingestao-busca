import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from sqlalchemy.pool import NullPool

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
PDF = ROOT / "document.pdf"
MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")


def collection_name(pdf=PDF, model=MODEL):
    version = hashlib.sha256(pdf.read_bytes()).hexdigest()
    return f"mba-04-02:{model}:{version}"


def open_store(embeddings=None, collection=None):
    if embeddings is None:
        require_key()
        embeddings = OpenAIEmbeddings(model=MODEL)
    port = os.getenv("POSTGRES_PORT", "55432")
    url = os.getenv("DATABASE_URL", f"postgresql+psycopg://postgres:postgres@localhost:{port}/rag")
    return PGVector(
        embeddings=embeddings,
        collection_name=collection or collection_name(),
        connection=url,
        use_jsonb=True,
        engine_args={"poolclass": NullPool},
    )


def require_key():
    if not os.getenv("OPENAI_API_KEY", "").strip():
        raise SystemExit("Preencha OPENAI_API_KEY no .env e recrie o serviço cli se usar Docker.")
