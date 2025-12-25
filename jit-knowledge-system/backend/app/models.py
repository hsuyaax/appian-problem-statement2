"""
models.py - All Pydantic models for JIT Knowledge System
"""

from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ============================================================================
# ENUMS
# ============================================================================

class ClaimType(str, Enum):
    FLOOD = "flood"
    FIRE = "fire"
    WIND = "wind"
    HAIL = "hail"
    THEFT = "theft"
    LIABILITY = "liability"
    AUTO = "auto"
    HEALTH = "health"


class PropertyType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class WorkflowStage(str, Enum):
    INTAKE = "intake"
    INVESTIGATION = "investigation"
    ADJUDICATION = "adjudication"
    PAYOUT = "payout"
    CLOSED = "closed"


class DocType(str, Enum):
    POLICY = "policy"
    REGULATION = "regulation"
    SOP = "sop"
    GUIDELINE = "guideline"


class DocStatus(str, Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    ARCHIVED = "archived"


# ============================================================================
# CASE CONTEXT (Input for retrieval)
# ============================================================================

class CaseContext(BaseModel):
    """The case data that drives context-aware retrieval."""
    
    case_id: str = Field(..., example="FL-2024-88721")
    claim_type: ClaimType = Field(..., example="flood")
    state: str = Field(..., min_length=2, max_length=2, example="FL")
    property_type: PropertyType = Field(default=PropertyType.RESIDENTIAL)
    workflow_stage: WorkflowStage = Field(default=WorkflowStage.INTAKE)
    
    # Claim-specific fields
    loss_date: Optional[date] = None
    has_basement: bool = False
    flood_zone: Optional[str] = Field(default=None, example="AE")
    
    # Agent activity (for reactive suggestions)
    current_field: Optional[str] = Field(default=None, example="coverage_decision")
    
    def to_query(self) -> str:
        """Convert case context to semantic search query."""
        parts = [
            f"{self.claim_type.value} insurance claim",
            f"{self.state} state",
            f"{self.property_type.value} property",
        ]
        
        if self.claim_type == ClaimType.FLOOD:
            if self.has_basement:
                parts.append("basement coverage exclusion")
            if self.flood_zone:
                parts.append(f"flood zone {self.flood_zone}")
        
        if self.claim_type == ClaimType.FIRE:
            parts.append("fire damage coverage")
        
        if self.workflow_stage == WorkflowStage.ADJUDICATION:
            parts.append("coverage determination")
        elif self.workflow_stage == WorkflowStage.PAYOUT:
            parts.append("payment limits calculation")
        
        return " ".join(parts)


# ============================================================================
# DOCUMENT MODELS
# ============================================================================

class DocumentCreate(BaseModel):
    """Request body for document upload."""
    
    title: str = Field(..., min_length=1, max_length=500)
    doc_type: DocType
    jurisdiction: Optional[str] = Field(default=None, max_length=10)
    claim_types: list[str] = Field(default_factory=list)
    effective_date: Optional[date] = None
    version: str = Field(default="1.0")


class Document(BaseModel):
    """Document record from database."""
    
    id: str
    title: str
    doc_type: DocType
    jurisdiction: Optional[str]
    claim_types: list[str]
    effective_date: Optional[date]
    version: str
    status: DocStatus
    file_path: str
    file_name: str
    total_pages: int
    total_chunks: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DocumentList(BaseModel):
    """Response for listing documents."""
    
    documents: list[Document]
    total: int


# ============================================================================
# CHUNK MODELS
# ============================================================================

class Chunk(BaseModel):
    """A chunk of document content."""
    
    id: str
    document_id: str
    content: str
    page_number: Optional[int]
    section_id: Optional[str]
    section_title: Optional[str]
    start_char: Optional[int]
    end_char: Optional[int]
    chunk_index: int
    
    class Config:
        from_attributes = True


# ============================================================================
# CITATION & RETRIEVAL MODELS
# ============================================================================

class Citation(BaseModel):
    """Verifiable citation linking to source document."""
    
    document_id: str
    document_title: str
    doc_type: DocType
    jurisdiction: Optional[str]
    version: str
    page_number: Optional[int]
    section_id: Optional[str]
    section_title: Optional[str]
    cited_text: str
    relevance_score: float
    deep_link: str


class RetrievalRequest(BaseModel):
    """Request for context-aware retrieval."""
    
    case_context: CaseContext
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievalResponse(BaseModel):
    """Response with relevant citations."""
    
    query_generated: str
    results: list[Citation]
    total_results: int
    retrieval_time_ms: int
    has_recent_updates: bool = False


# ============================================================================
# API RESPONSE MODELS
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str = "ok"
    version: str = "1.0.0"
    documents_count: int = 0
    chunks_count: int = 0


class UploadResponse(BaseModel):
    """Response after document upload."""
    
    document_id: str
    title: str
    total_pages: int
    total_chunks: int
    message: str


class ErrorResponse(BaseModel):
    """Standard error response."""
    
    error: str
    detail: Optional[str] = None
