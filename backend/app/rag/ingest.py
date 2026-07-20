"""
Ingests threat intel documents from the sample dataset + DB into ChromaDB.
"""
import json
from pathlib import Path
from app.rag.vector_store import upsert_documents

INTEL_PATH = Path(__file__).parent.parent / "data" / "sample_threat_intel.json"


def ingest_sample_intel():
    with open(INTEL_PATH) as f:
        docs = json.load(f)
    upsert_documents(docs)
    return len(docs)


def ingest_db_docs(docs_from_db: list):
    formatted = [
        {
            "id": d.id,
            "title": d.title,
            "content": d.content,
            "source": d.source,
            "tags": d.tags or [],
        }
        for d in docs_from_db
    ]
    if formatted:
        upsert_documents(formatted)
    return len(formatted)