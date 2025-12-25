"""
ingestion.py - PDF processing, text extraction, and chunking
"""

import json
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

import pdfplumber
from sqlalchemy.orm import Session

from .database import (
    DocumentModel,
    ChunkModel,
    DOCUMENTS_DIR,
    extract_keywords,
)
from .models import DocumentCreate


MAX_CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


@dataclass
class ExtractedPage:
    page_number: int
    text: str
    start_char: int


@dataclass
class TextChunk:
    content: str
    page_number: int
    section_id: str | None
    section_title: str | None
    start_char: int
    end_char: int
    chunk_index: int


def extract_pdf(file_path: Path) -> list[ExtractedPage]:
    """Extract text from PDF with page tracking."""
    pages = []
    global_char_pos = 0
    
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            text = clean_text(text)
            
            pages.append(ExtractedPage(
                page_number=i + 1,
                text=text,
                start_char=global_char_pos,
            ))
            
            global_char_pos += len(text) + 1
    
    return pages


def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    return text.strip()


# Pattern for section headers
SECTION_PATTERN = re.compile(
    r'^(?:Section\s+)?(\d+(?:\.\d+)*)\s*[:\.]?\s*([A-Z][^\n]{0,100})',
    re.MULTILINE
)


def detect_sections(text: str) -> list[tuple[str, str, int]]:
    """Detect section headers in text."""
    sections = []
    for match in SECTION_PATTERN.finditer(text):
        section_id = match.group(1)
        section_title = match.group(2).strip()
        start_pos = match.start()
        sections.append((section_id, section_title, start_pos))
    return sections


def chunk_text(pages: list[ExtractedPage]) -> list[TextChunk]:
    """Split document into chunks."""
    chunks = []
    chunk_index = 0
    
    # Build full text and page map
    full_text = ""
    page_boundaries = []
    
    for page in pages:
        page_boundaries.append((len(full_text), page.page_number))
        full_text += page.text + "\n"
    
    sections = detect_sections(full_text)
    paragraphs = split_paragraphs(full_text)
    
    current_chunk = ""
    current_start = 0
    
    for para_text, para_start, para_end in paragraphs:
        if len(current_chunk) + len(para_text) > MAX_CHUNK_SIZE and current_chunk:
            chunk = create_chunk(
                content=current_chunk.strip(),
                start_char=current_start,
                end_char=current_start + len(current_chunk),
                chunk_index=chunk_index,
                page_boundaries=page_boundaries,
                sections=sections,
            )
            chunks.append(chunk)
            chunk_index += 1
            
            overlap_start = max(0, len(current_chunk) - CHUNK_OVERLAP)
            current_chunk = current_chunk[overlap_start:] + para_text
            current_start = current_start + overlap_start
        else:
            if not current_chunk:
                current_start = para_start
            current_chunk += para_text
    
    if current_chunk.strip():
        chunk = create_chunk(
            content=current_chunk.strip(),
            start_char=current_start,
            end_char=current_start + len(current_chunk),
            chunk_index=chunk_index,
            page_boundaries=page_boundaries,
            sections=sections,
        )
        chunks.append(chunk)
    
    return chunks


def split_paragraphs(text: str) -> list[tuple[str, int, int]]:
    """Split text into paragraphs."""
    paragraphs = []
    pattern = r'\n\s*\n|(?<=[.!?])\s+'
    
    last_end = 0
    for match in re.finditer(pattern, text):
        para_text = text[last_end:match.start()]
        if para_text.strip():
            paragraphs.append((para_text + " ", last_end, match.start()))
        last_end = match.end()
    
    if last_end < len(text):
        para_text = text[last_end:]
        if para_text.strip():
            paragraphs.append((para_text, last_end, len(text)))
    
    return paragraphs


def create_chunk(
    content: str,
    start_char: int,
    end_char: int,
    chunk_index: int,
    page_boundaries: list[tuple[int, int]],
    sections: list[tuple[str, str, int]],
) -> TextChunk:
    """Create a TextChunk with metadata."""
    # Find page number
    page_number = 1
    for boundary_start, page_num in reversed(page_boundaries):
        if start_char >= boundary_start:
            page_number = page_num
            break
    
    # Find section
    section_id = None
    section_title = None
    for sec_id, sec_title, sec_start in reversed(sections):
        if start_char >= sec_start:
            section_id = sec_id
            section_title = sec_title
            break
    
    return TextChunk(
        content=content,
        page_number=page_number,
        section_id=section_id,
        section_title=section_title,
        start_char=start_char,
        end_char=end_char,
        chunk_index=chunk_index,
    )


def ingest_document(
    db: Session,
    file_path: Path,
    file_name: str,
    metadata: DocumentCreate,
) -> tuple[str, int, int]:
    """Ingest a PDF document into the system."""
    doc_id = str(uuid.uuid4())
    
    # Move file to documents directory
    dest_path = DOCUMENTS_DIR / f"{doc_id}.pdf"
    file_path.rename(dest_path)
    
    # Extract text
    pages = extract_pdf(dest_path)
    total_pages = len(pages)
    
    # Chunk the text
    chunks = chunk_text(pages)
    total_chunks = len(chunks)
    
    # Create document record
    doc = DocumentModel(
        id=doc_id,
        title=metadata.title,
        doc_type=metadata.doc_type.value,
        jurisdiction=metadata.jurisdiction,
        effective_date=metadata.effective_date,
        version=metadata.version,
        file_path=str(dest_path),
        file_name=file_name,
        total_pages=total_pages,
        total_chunks=total_chunks,
    )
    doc.set_claim_types(metadata.claim_types)
    db.add(doc)
    
    # Store chunks
    for chunk in chunks:
        keywords = extract_keywords(chunk.content)
        
        chunk_record = ChunkModel(
            id=str(uuid.uuid4()),
            document_id=doc_id,
            content=chunk.content,
            page_number=chunk.page_number,
            section_id=chunk.section_id,
            section_title=chunk.section_title,
            start_char=chunk.start_char,
            end_char=chunk.end_char,
            chunk_index=chunk.chunk_index,
            keywords=json.dumps(keywords),
        )
        db.add(chunk_record)
    
    db.commit()
    
    return doc_id, total_pages, total_chunks
