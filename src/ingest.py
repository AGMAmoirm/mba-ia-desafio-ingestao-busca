import uuid

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from settings import PDF, open_store


def read_chunks(path=PDF):
    pages = PyPDFLoader(str(path)).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(pages)
    if not chunks:
        raise ValueError("O PDF não contém texto extraível.")
    for chunk in chunks:
        chunk.metadata["source"] = path.name
    return chunks


def ingest_pdf(store=None):
    store = store if store is not None else open_store()
    chunks = read_chunks()
    ids = [str(uuid.uuid5(uuid.NAMESPACE_URL, f"{store.collection_name}/{i}"))
           for i in range(len(chunks))]
    store.add_documents(chunks, ids=ids)
    return len(chunks)


if __name__ == "__main__":
    print(f"Ingestão concluída: {ingest_pdf()} trechos em pgvector.")
