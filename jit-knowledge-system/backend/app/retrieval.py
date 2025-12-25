"""
retrieval.py - Context-aware search and ranking
"""

import time
from datetime import date, timedelta
from sqlalchemy.orm import Session

from .database import (
    DocumentModel,
    ChunkModel,
    search_chunks,
    get_document_by_id,
)
from .models import (
    CaseContext,
    Citation,
    RetrievalResponse,
    DocType,
)


def retrieve_for_context(
    db: Session,
    case_context: CaseContext,
    top_k: int = 5,
) -> RetrievalResponse:
    """Retrieve relevant document chunks for a case context."""
    start_time = time.time()
    
    # Generate query from case context
    query = case_context.to_query()
    
    # Search using keyword matching
    results = search_chunks(
        db=db,
        query=query,
        jurisdiction=case_context.state,
        claim_types=[case_context.claim_type.value],
        top_k=top_k * 2,  # Get extra for reranking
    )
    
    # Build citations with reranking
    citations = []
    for chunk, doc, base_score in results:
        # Calculate rerank score
        final_score = calculate_rerank_score(
            base_score=base_score,
            case_context=case_context,
            doc=doc,
            chunk=chunk,
        )
        
        citation = Citation(
            document_id=doc.id,
            document_title=doc.title,
            doc_type=DocType(doc.doc_type),
            jurisdiction=doc.jurisdiction,
            version=doc.version,
            page_number=chunk.page_number,
            section_id=chunk.section_id,
            section_title=chunk.section_title,
            cited_text=truncate_text(chunk.content, 300),
            relevance_score=round(final_score, 3),
            deep_link=f"/api/documents/{doc.id}/pdf#page={chunk.page_number}",
        )
        citations.append(citation)
    
    # Sort and deduplicate
    citations.sort(key=lambda c: c.relevance_score, reverse=True)
    citations = deduplicate_citations(citations)[:top_k]
    
    elapsed_ms = int((time.time() - start_time) * 1000)
    
    # Check for recent updates
    has_recent = any(
        doc_was_recently_updated(db, c.document_id) for c in citations
    )
    
    return RetrievalResponse(
        query_generated=query,
        results=citations,
        total_results=len(citations),
        retrieval_time_ms=elapsed_ms,
        has_recent_updates=has_recent,
    )


def calculate_rerank_score(
    base_score: float,
    case_context: CaseContext,
    doc: DocumentModel,
    chunk: ChunkModel,
) -> float:
    """Calculate final relevance score."""
    score = base_score * 0.5  # Base similarity weight
    
    # Jurisdiction match (25%)
    if doc.jurisdiction:
        if doc.jurisdiction == case_context.state:
            score += 0.25
        elif doc.jurisdiction == "federal":
            score += 0.15
    else:
        score += 0.10
    
    # Claim type match (15%)
    doc_claim_types = doc.get_claim_types()
    if doc_claim_types:
        if case_context.claim_type.value in doc_claim_types:
            score += 0.15
    else:
        score += 0.08
    
    # Recency (5%)
    if doc.effective_date:
        days_old = (date.today() - doc.effective_date).days
        if days_old < 90:
            score += 0.05
        elif days_old < 365:
            score += 0.03
    
    # Section relevance (5%)
    if chunk.section_title:
        section_lower = chunk.section_title.lower()
        stage = case_context.workflow_stage.value
        
        stage_keywords = {
            "intake": ["eligibility", "requirements", "coverage"],
            "investigation": ["documentation", "evidence", "inspection"],
            "adjudication": ["determination", "decision", "coverage", "exclusion"],
            "payout": ["payment", "limits", "calculation", "settlement"],
        }
        
        keywords = stage_keywords.get(stage, [])
        if any(kw in section_lower for kw in keywords):
            score += 0.05
    
    return min(score, 1.0)


def deduplicate_citations(citations: list[Citation]) -> list[Citation]:
    """Remove duplicate citations from same document/section."""
    seen = set()
    deduped = []
    
    for citation in citations:
        key = (citation.document_id, citation.section_id)
        if key not in seen:
            seen.add(key)
            deduped.append(citation)
    
    return deduped


def truncate_text(text: str, max_length: int) -> str:
    """Truncate text with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3].rsplit(' ', 1)[0] + "..."


def doc_was_recently_updated(db: Session, doc_id: str) -> bool:
    """Check if document was updated in last 30 days."""
    from datetime import datetime
    
    doc = get_document_by_id(db, doc_id)
    if not doc or not doc.updated_at:
        return False
    
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    return doc.updated_at > thirty_days_ago
