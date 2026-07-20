"""
RAG Threat Intelligence Agent - API endpoints.
Lets analysts ingest new threat-intel documents and query the knowledge
base in natural language, grounded via ChromaDB retrieval.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import datetime as dt

from app.database import get_db
from app.models import ThreatIntelDoc
from app.schemas import RAGQuery, RAGResponse
from app.rag.ingest import ingest_sample_intel, ingest_db_docs
from app.rag.vector_store import query as vector_query
from app.utils.logger import get_logger

router = APIRouter(prefix="/threat-intel", tags=["RAG Threat Intelligence"])
log = get_logger("threat_intel")


@router.post("/seed")
def seed_sample_intel(db: Session = Depends(get_db)):
    """Loads the bundled sample threat-intel corpus into both SQLite and ChromaDB."""
    import json
    from pathlib import Path
    path = Path(__file__).parent.parent / "data" / "sample_threat_intel.json"
    with open(path) as f:
        docs = json.load(f)

    for d in docs:
        existing = db.query(ThreatIntelDoc).filter(ThreatIntelDoc.title == d["title"]).first()
        if not existing:
            db.add(ThreatIntelDoc(title=d["title"], source=d["source"], content=d["content"], tags=d.get("tags", [])))
    db.commit()

    count = ingest_sample_intel()
    return {"status": "seeded", "documents": count}


@router.post("/documents")
def add_document(title: str, source: str, content: str, tags: list = None, db: Session = Depends(get_db)):
    doc = ThreatIntelDoc(title=title, source=source, content=content, tags=tags or [])
    db.add(doc)
    db.commit()
    db.refresh(doc)
    ingest_db_docs([doc])
    return {"status": "added", "id": doc.id}


@router.post("/query", response_model=RAGResponse)
def query_intel(req: RAGQuery):
    results = vector_query(req.query, top_k=req.top_k)
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    sources = []
    for doc, meta, dist in zip(docs, metas, distances):
        sources.append({
            "title": meta.get("title", "Untitled"),
            "source": meta.get("source", "unknown"),
            "snippet": doc[:500],
            "relevance": round(1 - dist, 3) if dist is not None else None,
        })

    if not sources:
        answer = "No relevant threat intelligence found in the knowledge base for this query."
    else:
        top = sources[0]
        answer = (
            f"Based on {len(sources)} matching document(s), the most relevant intel is "
            f"'{top['title']}' (source: {top['source']}). See sources below for full context."
        )

    return RAGResponse(answer=answer, sources=sources)


@router.get("/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(ThreatIntelDoc).order_by(ThreatIntelDoc.published_at.desc()).all()
    return [{"id": d.id, "title": d.title, "source": d.source, "tags": d.tags, "published_at": d.published_at} for d in docs]