"""
RAG Threat Intelligence - Vector store built on ChromaDB.
Uses ChromaDB's built-in default embedding function (all-MiniLM-L6-v2 via
sentence-transformers) so no external API key is required.
"""
import chromadb
from chromadb.utils import embedding_functions
from app.config import settings

_client = None
_collection = None

COLLECTION_NAME = "threat_intel"


def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    return _client


def get_collection():
    global _collection
    if _collection is None:
        client = get_client()
        embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=embed_fn,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def upsert_documents(docs: list):
    """docs: list of dicts with id, title, content, source, tags"""
    collection = get_collection()
    ids = [str(d["id"]) for d in docs]
    documents = [d["content"] for d in docs]
    metadatas = [{"title": d["title"], "source": d["source"], "tags": ",".join(d.get("tags", []))} for d in docs]
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)


def query(text: str, top_k: int = 4):
    collection = get_collection()
    if collection.count() == 0:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    return collection.query(query_texts=[text], n_results=min(top_k, max(collection.count(), 1)))