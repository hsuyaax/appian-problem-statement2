"""
main.py - FastAPI application with all routes
"""

import json
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated

from fastapi import FastAPI, File, Form, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from .database import (
    get_db,
    get_document_count,
    get_chunk_count,
    get_document_by_id,
    get_all_documents,
    delete_document,
    DocumentModel,
    DOCUMENTS_DIR,
)
from .models import (
    HealthResponse,
    Document,
    DocumentList,
    DocumentCreate,
    DocType,
    UploadResponse,
    RetrievalRequest,
    RetrievalResponse,
    ErrorResponse,
)
from .ingestion import ingest_document
from .retrieval import retrieve_for_context

# ============================================================================
# APP SETUP
# ============================================================================

app = FastAPI(
    title="JIT Knowledge System",
    description="Context-aware knowledge retrieval for case management",
    version="1.0.0",
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency for database session
def get_database():
    db = get_db()
    try:
        yield db
    finally:
        db.close()


DB = Annotated[Session, Depends(get_database)]


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check(db: DB):
    """Check system health and get stats."""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        documents_count=get_document_count(db),
        chunks_count=get_chunk_count(db),
    )


# ============================================================================
# DOCUMENT ENDPOINTS
# ============================================================================

@app.post(
    "/api/documents/upload",
    response_model=UploadResponse,
    tags=["Documents"],
    responses={400: {"model": ErrorResponse}},
)
async def upload_document(
    db: DB,
    file: UploadFile = File(...),
    title: str = Form(...),
    doc_type: DocType = Form(...),
    jurisdiction: str = Form(default=None),
    claim_types: str = Form(default="[]"),  # JSON array as string
    effective_date: str = Form(default=None),
    version: str = Form(default="1.0"),
):
    """
    Upload and ingest a PDF document.
    
    The document will be processed, chunked, and indexed for retrieval.
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Parse claim_types JSON
    try:
        claim_types_list = json.loads(claim_types)
    except json.JSONDecodeError:
        claim_types_list = []
    
    # Parse effective_date
    effective_date_parsed = None
    if effective_date:
        from datetime import datetime
        try:
            effective_date_parsed = datetime.strptime(effective_date, "%Y-%m-%d").date()
        except ValueError:
            pass
    
    # Save uploaded file temporarily
    with NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = Path(tmp.name)
    
    try:
        # Create metadata object
        metadata = DocumentCreate(
            title=title,
            doc_type=doc_type,
            jurisdiction=jurisdiction if jurisdiction else None,
            claim_types=claim_types_list,
            effective_date=effective_date_parsed,
            version=version,
        )
        
        # Ingest document
        doc_id, total_pages, total_chunks = ingest_document(
            db=db,
            file_path=tmp_path,
            file_name=file.filename,
            metadata=metadata,
        )
        
        return UploadResponse(
            document_id=doc_id,
            title=title,
            total_pages=total_pages,
            total_chunks=total_chunks,
            message=f"Document ingested successfully with {total_chunks} chunks",
        )
    
    except Exception as e:
        # Clean up temp file on error
        if tmp_path.exists():
            tmp_path.unlink()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/documents", response_model=DocumentList, tags=["Documents"])
def list_documents(db: DB):
    """List all ingested documents."""
    docs = get_all_documents(db)
    
    documents = []
    for doc in docs:
        documents.append(Document(
            id=doc.id,
            title=doc.title,
            doc_type=DocType(doc.doc_type),
            jurisdiction=doc.jurisdiction,
            claim_types=doc.get_claim_types(),
            effective_date=doc.effective_date,
            version=doc.version,
            status=doc.status,
            file_path=doc.file_path,
            file_name=doc.file_name,
            total_pages=doc.total_pages,
            total_chunks=doc.total_chunks,
            created_at=doc.created_at,
            updated_at=doc.updated_at,
        ))
    
    return DocumentList(documents=documents, total=len(documents))


@app.get(
    "/api/documents/{doc_id}",
    response_model=Document,
    tags=["Documents"],
    responses={404: {"model": ErrorResponse}},
)
def get_document(doc_id: str, db: DB):
    """Get document details by ID."""
    doc = get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return Document(
        id=doc.id,
        title=doc.title,
        doc_type=DocType(doc.doc_type),
        jurisdiction=doc.jurisdiction,
        claim_types=doc.get_claim_types(),
        effective_date=doc.effective_date,
        version=doc.version,
        status=doc.status,
        file_path=doc.file_path,
        file_name=doc.file_name,
        total_pages=doc.total_pages,
        total_chunks=doc.total_chunks,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
    )


@app.delete(
    "/api/documents/{doc_id}",
    tags=["Documents"],
    responses={404: {"model": ErrorResponse}},
)
def delete_document_endpoint(doc_id: str, db: DB):
    """Delete a document and all its chunks."""
    success = delete_document(db, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully"}


@app.get(
    "/api/documents/{doc_id}/pdf",
    tags=["Documents"],
    responses={404: {"model": ErrorResponse}},
)
def get_document_pdf(doc_id: str, db: DB):
    """Serve the original PDF file."""
    doc = get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    pdf_path = Path(doc.file_path)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="PDF file not found")
    
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=doc.file_name,
    )


# ============================================================================
# RETRIEVAL ENDPOINTS
# ============================================================================

@app.post(
    "/api/retrieve",
    response_model=RetrievalResponse,
    tags=["Retrieval"],
)
def retrieve_documents(request: RetrievalRequest, db: DB):
    """
    Retrieve relevant document chunks for a case context.
    
    This is the main endpoint for the Just-in-Time knowledge system.
    It analyzes the case context and returns the most relevant policy
    excerpts with verifiable citations.
    """
    return retrieve_for_context(
        db=db,
        case_context=request.case_context,
        top_k=request.top_k,
    )


# ============================================================================
# RUN DIRECTLY
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
