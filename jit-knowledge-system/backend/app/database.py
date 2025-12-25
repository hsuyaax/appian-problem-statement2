"""
database.py - SQLite + keyword-based search
Uses TF-IDF-like matching instead of heavy ML embeddings
"""

import json
import os
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlalchemy import create_engine, Column, String, Integer, Text, DateTime, Date, or_
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ============================================================================
# PATHS
# ============================================================================

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
SQLITE_PATH = DATA_DIR / "jit.db"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)

# ============================================================================
# SQLALCHEMY SETUP
# ============================================================================

Base = declarative_base()


class DocumentModel(Base):
    """SQLAlchemy model for documents table."""
    
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True)
    title = Column(String(500), nullable=False)
    doc_type = Column(String(20), nullable=False)
    jurisdiction = Column(String(10))
    claim_types = Column(Text)  # JSON string
    effective_date = Column(Date)
    version = Column(String(20), default="1.0")
    status = Column(String(20), default="active")
    file_path = Column(String(1000), nullable=False)
    file_name = Column(String(500), nullable=False)
    total_pages = Column(Integer, default=0)
    total_chunks = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_claim_types(self) -> list[str]:
        if self.claim_types:
            return json.loads(self.claim_types)
        return []
    
    def set_claim_types(self, types: list[str]):
        self.claim_types = json.dumps(types)


class ChunkModel(Base):
    """SQLAlchemy model for chunks table."""
    
    __tablename__ = "chunks"
    
    id = Column(String(36), primary_key=True)
    document_id = Column(String(36), nullable=False, index=True)
    content = Column(Text, nullable=False)
    page_number = Column(Integer)
    section_id = Column(String(50))
    section_title = Column(String(500))
    start_char = Column(Integer)
    end_char = Column(Integer)
    chunk_index = Column(Integer, nullable=False)
    keywords = Column(Text)  # JSON list of keywords


# Create engine and session
engine = create_engine(f"sqlite:///{SQLITE_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(engine)


def get_db() -> Session:
    return SessionLocal()


# ============================================================================
# TEXT PROCESSING
# ============================================================================

STOPWORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
    'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'must', 'shall', 'can', 'need',
    'this', 'that', 'these', 'those', 'it', 'its', 'they', 'them', 'their',
    'all', 'each', 'every', 'both', 'few', 'more', 'most', 'other', 'some',
    'such', 'no', 'not', 'only', 'same', 'so', 'than', 'too', 'very',
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r'[a-z]+', text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def extract_keywords(text: str, max_keywords: int = 30) -> list[str]:
    tokens = tokenize(text)
    counter = Counter(tokens)
    return [word for word, _ in counter.most_common(max_keywords)]


def compute_similarity(query_tokens: list[str], doc_keywords: list[str]) -> float:
    if not query_tokens or not doc_keywords:
        return 0.0
    
    query_set = set(query_tokens)
    doc_set = set(doc_keywords)
    
    intersection = len(query_set & doc_set)
    
    if intersection == 0:
        return 0.0
    
    # Ratio of query terms found in document
    recall = intersection / len(query_set)
    # Ratio of document terms that match query
    precision = intersection / len(doc_set)
    
    # F1-like score
    if recall + precision == 0:
        return 0.0
    
    return 2 * (recall * precision) / (recall + precision)


def search_chunks(
    db: Session,
    query: str,
    jurisdiction: str = None,
    claim_types: list[str] = None,
    top_k: int = 5
) -> list[tuple]:
    """Search chunks using keyword matching."""
    query_tokens = tokenize(query)
    
    if not query_tokens:
        return []
    
    # Build query
    q = db.query(ChunkModel, DocumentModel).join(
        DocumentModel, ChunkModel.document_id == DocumentModel.id
    ).filter(DocumentModel.status == 'active')
    
    # Filter by jurisdiction
    if jurisdiction:
        q = q.filter(
            or_(
                DocumentModel.jurisdiction == jurisdiction,
                DocumentModel.jurisdiction == 'federal',
                DocumentModel.jurisdiction.is_(None)
            )
        )
    
    results = q.all()
    
    # Score each chunk
    scored = []
    for chunk, doc in results:
        # Get keywords
        if chunk.keywords:
            doc_keywords = json.loads(chunk.keywords)
        else:
            doc_keywords = tokenize(chunk.content)
        
        score = compute_similarity(query_tokens, doc_keywords)
        
        # Boost for claim type match
        if claim_types:
            doc_claims = doc.get_claim_types()
            if any(ct in doc_claims for ct in claim_types):
                score += 0.2
        
        if score > 0.05:
            scored.append((chunk, doc, min(score, 1.0)))
    
    scored.sort(key=lambda x: x[2], reverse=True)
    return scored[:top_k]


# ============================================================================
# DATABASE HELPERS
# ============================================================================

def get_document_count(db: Session) -> int:
    return db.query(DocumentModel).count()


def get_chunk_count(db: Session) -> int:
    return db.query(ChunkModel).count()


def get_document_by_id(db: Session, doc_id: str) -> Optional[DocumentModel]:
    return db.query(DocumentModel).filter(DocumentModel.id == doc_id).first()


def get_all_documents(db: Session) -> list[DocumentModel]:
    return db.query(DocumentModel).order_by(DocumentModel.created_at.desc()).all()


def delete_document(db: Session, doc_id: str) -> bool:
    doc = get_document_by_id(db, doc_id)
    if not doc:
        return False
    
    db.query(ChunkModel).filter(ChunkModel.document_id == doc_id).delete()
    db.delete(doc)
    db.commit()
    
    if doc.file_path and os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    
    return True


# Initialize on import
init_db()
