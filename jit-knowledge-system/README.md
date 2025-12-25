# JIT Knowledge System

**Intelligent Knowledge Retrieval for Complex Case Management**

A context-aware document retrieval system that proactively surfaces relevant policies, regulations, and SOPs to insurance claims agents based on the active case context.

---

## Features

- **Context-Aware Retrieval**: Analyzes case data (claim type, state, property details) and automatically surfaces relevant policy excerpts
- **Verifiable Citations**: Every suggestion includes exact page number, section ID, and deep links to source documents
- **Real-time Updates**: Knowledge panel updates as agents edit case fields
- **Hybrid Search**: Combines semantic similarity with metadata filtering for precise results
- **Local-First**: Runs entirely on your machine with no external API dependencies

---

## Tech Stack

| Layer | Technology | Version |
|-------|------------|---------|
| Backend | FastAPI | 0.109.2 |
| Vector DB | ChromaDB | 0.4.24 |
| Metadata DB | SQLite | 3.x |
| Embeddings | sentence-transformers | 2.5.1 |
| PDF Parsing | pdfplumber | 0.10.4 |
| Frontend | React + Vite | 18.2 / 5.1 |
| Styling | Tailwind CSS | 3.4.1 |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+

### 1. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Create Sample Documents

```bash
cd ../scripts
python create_sample_docs.py
```

### 3. Start Backend Server

```bash
cd ../backend
python run.py
```

API available at: http://localhost:8000
API docs at: http://localhost:8000/docs

### 4. Ingest Sample Documents

```bash
cd ../scripts
python ingest_samples.py
```

### 5. Setup Frontend

```bash
cd ../frontend
npm install
npm run dev
```

UI available at: http://localhost:5173

---

## Project Structure

```
jit-knowledge-system/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app + routes
│   │   ├── models.py         # Pydantic models
│   │   ├── database.py       # SQLite + ChromaDB
│   │   ├── ingestion.py      # PDF processing
│   │   └── retrieval.py      # Search logic
│   ├── data/                 # Runtime data
│   ├── sample_docs/          # Sample PDFs
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── components/
│   └── package.json
└── scripts/
    ├── create_sample_docs.py
    └── ingest_samples.py
```

---

## API Reference

### Main Endpoint: POST /api/retrieve

```json
{
  "case_context": {
    "case_id": "FL-2024-88721",
    "claim_type": "flood",
    "state": "FL",
    "property_type": "residential",
    "workflow_stage": "adjudication",
    "has_basement": true,
    "flood_zone": "AE"
  },
  "top_k": 5
}
```

### Response

```json
{
  "query_generated": "flood insurance claim FL state residential property basement coverage...",
  "results": [
    {
      "document_id": "abc-123",
      "document_title": "Florida Flood Insurance Policy Guidelines",
      "page_number": 2,
      "section_id": "3.2",
      "section_title": "Basement Coverage Exclusions",
      "cited_text": "For residential properties in flood zones A, AE...",
      "relevance_score": 0.89,
      "deep_link": "/api/documents/abc-123/pdf#page=2"
    }
  ],
  "total_results": 5,
  "retrieval_time_ms": 127
}
```

### Other Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Health check |
| POST | /api/documents/upload | Upload PDF |
| GET | /api/documents | List documents |
| GET | /api/documents/{id} | Get document |
| DELETE | /api/documents/{id} | Delete document |
| GET | /api/documents/{id}/pdf | Download PDF |

---

## How It Works

### Retrieval Pipeline

```
Case Context → Query Generation → Metadata Filtering → Semantic Search → Reranking → Citations
```

1. Case fields converted to semantic search query
2. Metadata filters narrow candidates (jurisdiction, claim type)
3. Vector similarity finds relevant chunks
4. Reranking boosts by specificity and recency
5. Citations include exact source locations

### Reranking Weights

| Factor | Weight |
|--------|--------|
| Semantic Similarity | 40% |
| Jurisdiction Match | 20% |
| Claim Type Match | 20% |
| Recency | 10% |
| Section Relevance | 10% |

---

## Sample Documents

1. **Florida Flood Insurance Policy** - Basement exclusions, flood zones, coverage limits
2. **California Wildfire Guidelines** - Fire hazard zones, defensible space requirements
3. **General Claims SOP** - Intake procedures, investigation, settlement authority

---

## License

MIT
