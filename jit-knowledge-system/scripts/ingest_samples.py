#!/usr/bin/env python3
"""
ingest_samples.py - Ingest sample policy documents into the JIT Knowledge System
"""

import sys
from pathlib import Path

# Add backend to path
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
BACKEND_DIR = PROJECT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.database import get_db, init_db
from app.ingestion import ingest_document
from app.models import DocumentCreate, DocType


SAMPLE_DOCS = [
    {
        "file": "florida_flood_policy_2024.pdf",
        "title": "Florida Flood Insurance Policy Guidelines",
        "doc_type": DocType.POLICY,
        "jurisdiction": "FL",
        "claim_types": ["flood"],
        "effective_date": "2024-01-01",
        "version": "2.0",
    },
    {
        "file": "california_fire_guidelines_2024.pdf",
        "title": "California Wildfire Insurance Guidelines",
        "doc_type": DocType.GUIDELINE,
        "jurisdiction": "CA",
        "claim_types": ["fire"],
        "effective_date": "2024-03-01",
        "version": "1.5",
    },
    {
        "file": "general_claims_sop_2024.pdf",
        "title": "Standard Operating Procedures: Claims Processing",
        "doc_type": DocType.SOP,
        "jurisdiction": None,  # Applies to all jurisdictions
        "claim_types": ["flood", "fire", "wind", "hail", "theft", "liability", "auto", "health"],
        "effective_date": "2024-01-01",
        "version": "3.0",
    },
]


def ingest_all():
    """Ingest all sample documents."""
    from datetime import datetime
    
    sample_docs_dir = BACKEND_DIR / "sample_docs"
    
    if not sample_docs_dir.exists():
        print(f"Sample docs directory not found: {sample_docs_dir}")
        print("Run create_sample_docs.py first!")
        return
    
    # Initialize database
    init_db()
    db = get_db()
    
    print("Ingesting sample documents...")
    print("-" * 50)
    
    for doc_info in SAMPLE_DOCS:
        file_path = sample_docs_dir / doc_info["file"]
        
        if not file_path.exists():
            print(f"SKIP: {doc_info['file']} not found")
            continue
        
        # Parse effective date
        effective_date = None
        if doc_info.get("effective_date"):
            effective_date = datetime.strptime(doc_info["effective_date"], "%Y-%m-%d").date()
        
        # Create metadata
        metadata = DocumentCreate(
            title=doc_info["title"],
            doc_type=doc_info["doc_type"],
            jurisdiction=doc_info.get("jurisdiction"),
            claim_types=doc_info.get("claim_types", []),
            effective_date=effective_date,
            version=doc_info.get("version", "1.0"),
        )
        
        try:
            # Copy file to temp location (ingestion moves it)
            import shutil
            import tempfile
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                shutil.copy(file_path, tmp.name)
                tmp_path = Path(tmp.name)
            
            # Ingest
            doc_id, pages, chunks = ingest_document(
                db=db,
                file_path=tmp_path,
                file_name=doc_info["file"],
                metadata=metadata,
            )
            
            print(f"OK: {doc_info['title']}")
            print(f"    ID: {doc_id}")
            print(f"    Pages: {pages}, Chunks: {chunks}")
            
        except Exception as e:
            print(f"ERROR: {doc_info['title']}: {e}")
    
    db.close()
    print("-" * 50)
    print("Done!")


if __name__ == "__main__":
    ingest_all()
