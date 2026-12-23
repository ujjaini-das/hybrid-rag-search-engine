# Hybrid RAG & Business Intelligence Platform

A full-stack AI application combining **Hybrid Retrieval-Augmented Generation (RAG)** with a structured Business Intelligence data-processing pipeline.

The RAG engine combines semantic search, BM25 keyword retrieval, Reciprocal Rank Fusion (RRF), optional Cross-Encoder reranking, and LLM-powered answer generation with source citations.

The Business Intelligence pipeline supports structured data ingestion, data cleaning, entity resolution, business classification, batch processing, and evaluation through REST APIs.

## Live Demo

- **Frontend:** https://hybrid-rag-search-engine-1.onrender.com
- **Backend API:** https://hybrid-rag-search-engine-6v2g.onrender.com
- **API Documentation:** https://hybrid-rag-search-engine-6v2g.onrender.com/docs
- **GitHub:** https://github.com/ujjaini-das/hybrid-rag-search-engine

> The backend uses Render's free tier and may experience cold starts after periods of inactivity.

## Project Screenshots

### 1. Main Dashboard

![Main Dashboard](screenshots/dashboard.png)

### 2. RAG Search Results

![RAG Search Results](screenshots/rag-search-results.png)

### 3. Evaluation Dashboard

![Evaluation Dashboard](screenshots/evaluation-dashboard.png)

## Project Highlights

### Hybrid RAG Search Engine

- Hybrid semantic and keyword-based document retrieval.
- Reciprocal Rank Fusion for combining search results.
- Optional Cross-Encoder reranking.
- LLM-powered answers with retrieved source information.
- Redis semantic caching with graceful fallback.
- Streaming search responses.
- Search history and query analytics.
- Retrieval evaluation and benchmark comparison.

### Business Intelligence Pipeline

- CSV and Excel structured-data ingestion.
- Data cleaning, validation, and duplicate detection.
- Fuzzy entity matching and conflict detection.
- Rule-based business classification with ML fallback.
- Confidence-based classification decisions.
- Manual-review handling for uncertain predictions.
- SQLite persistence using SQLAlchemy.
- Batch-level processing statistics and logs.
- Business Intelligence evaluation reports.

### Dashboard

- React-based interactive interface.
- Graphite and teal glassmorphism design.
- Dark and light theme support.
- Responsive layout.
- Search history and analytics.
- Retrieval evaluation dashboard.

---

## Architecture

### Overall System

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D[RAG Search API]
    C --> E[Business Intelligence APIs]

    D --> F[Semantic Search]
    D --> G[BM25 Search]

    F --> H[Qdrant]
    H --> I[RRF Fusion]
    G --> I

    I --> J[Cross Encoder Reranking]
    J --> K[Context Construction]
    K --> L[Groq LLM]
    L --> M[Answer with Sources]

    E --> N[Structured Ingestion]
    N --> O[Data Cleaning and Validation]
    O --> P[Entity Resolution]
    P --> Q[Business Classification]
    Q --> R[SQLite Database]
    R --> S[Batch Statistics and Evaluation]
```

### RAG Retrieval Pipeline

```mermaid
flowchart TD
    A[User Query] --> B[Query Routing]
    B --> C[Semantic Retrieval]
    B --> D[BM25 Retrieval]

    C --> E[Qdrant Vector Search]
    E --> F[Reciprocal Rank Fusion]
    D --> F

    F --> G[Optional Cross Encoder]
    G --> H[Retrieved Context]
    H --> I[Groq LLM]
    I --> J[Generated Answer and Sources]
```

### Business Intelligence Pipeline

```mermaid
flowchart TD
    A[CSV / XLSX / XLS Upload] --> B[Structured File Loader]
    B --> C[Data Cleaning]
    C --> D[Validation and Duplicate Detection]
    D --> E[Normalized Business Records]

    E --> F[Entity Resolution]
    F --> G{Match Confidence}

    G -->|High Confidence| H[Automatic Match]
    G -->|Uncertain| I[Manual Review]
    G -->|No Match| J[Unmatched Record]

    E --> K[Business Classification]
    K --> L[Rule Based Classification]
    L --> M{Classification Confidence}

    M -->|High Confidence| N[Classified Record]
    M -->|Uncertain| O[ML Fallback / Manual Review]

    H --> P[SQLite Persistence]
    I --> P
    J --> P
    N --> P
    O --> P

    P --> Q[Batch Statistics and Evaluation]
```

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite |
| Backend | Python, FastAPI |
| Embeddings | Google Gemini Embeddings |
| LLM | Groq |
| Vector Database | Qdrant |
| Keyword Retrieval | BM25, rank-bm25 |
| Hybrid Retrieval | Reciprocal Rank Fusion |
| Reranking | Sentence Transformers Cross-Encoder |
| Caching | Redis |
| Structured Data | Pandas, OpenPyXL, xlrd |
| Entity Resolution | RapidFuzz |
| Classification | Rule-based classification, scikit-learn |
| Database | SQLite, SQLAlchemy |
| Evaluation | Custom retrieval and Business Intelligence metrics |
| Testing | Pytest, Vitest, React Testing Library |
| CI/CD | GitHub Actions |
| Deployment | Render |

---

## Project Structure

```text
hybrid-rag-search-engine/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── cache/
│   │   ├── classification/
│   │   ├── data_quality/
│   │   ├── database/
│   │   ├── embeddings/
│   │   ├── entity_resolution/
│   │   ├── evaluation/
│   │   ├── ingestion/
│   │   ├── llm/
│   │   ├── rag/
│   │   ├── reranking/
│   │   ├── retrieval/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── storage/
│   │   └── main.py
│   │
│   ├── data/
│   ├── evaluation_reports/
│   ├── sample_data/
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── ThemeToggle.jsx
│   │   └── ThemeToggle.css
│   ├── package.json
│   └── vite.config.js
│
├── screenshots/
│   ├── dashboard.png
│   ├── rag-search-results.png
│   └── evaluation-dashboard.png
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.12 recommended.
- Node.js and npm.
- Git.
- Docker Desktop.
- Gemini API key.
- Groq API key.
- Qdrant instance.
- Redis instance (optional; caching gracefully falls back when unavailable).

### 1. Clone the Repository

```bash
git clone https://github.com/ujjaini-das/hybrid-rag-search-engine.git

cd hybrid-rag-search-engine
```

### 2. Configure Environment Variables

Create a `.env` file inside the `backend` directory.

Use `backend/.env.example` as the reference for the required variable names.

Typical configuration:

```env
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key

QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=

REDIS_URL=redis://localhost:6379
```

Use the appropriate service URLs for your environment. Docker Compose service names such as `qdrant` and `redis` should be used when the backend runs inside the same Docker Compose network.

Never commit API keys or your `.env` file.

### 3. Install Backend Dependencies

From the project root, open PowerShell:

```powershell
cd backend

python -m venv ..\venv

..\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

### 4. Start Backend Services

Open Docker Desktop.

From the project root, start Qdrant and Redis:

```powershell
docker compose up -d qdrant redis
```

Start the FastAPI backend from the `backend` directory:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Initialize Document Storage

The RAG search system requires its document collection and indexed documents to be available in Qdrant.

Use the project's existing document ingestion and storage initialization workflow. If your checkout includes the following initialization module, it can be used:

```powershell
python -m app.storage.test_qdrant_storage
```

This requires valid embedding credentials and a reachable Qdrant instance.

### 6. Start the Frontend

Open another terminal:

```powershell
cd frontend

npm install
```

Create `frontend/.env.local`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## API Documentation

### Existing RAG APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Health check |
| POST | `/api/search` | Search and generate a RAG answer |
| POST | `/api/search/stream` | Stream search responses |
| GET | `/api/evaluation` | Retrieve RAG evaluation results |

### Business Intelligence APIs

All Business Intelligence endpoints use the `/api/business-intelligence` prefix.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/business-intelligence/ingest` | Upload and process CSV or Excel data |
| POST | `/api/business-intelligence/entity-resolution` | Upload two datasets for entity matching |
| GET | `/api/business-intelligence/batches/{batch_id}` | Retrieve batch processing statistics |
| GET | `/api/business-intelligence/batches/{batch_id}/records` | Retrieve batch records with pagination |
| GET | `/api/business-intelligence/evaluation` | Retrieve consolidated BI evaluation |

### Example Search Request

```http
POST /api/search
Content-Type: application/json
```

```json
{
  "query": "How does FastAPI work?"
}
```

### Structured Data Ingestion

Endpoint:

```text
POST /api/business-intelligence/ingest
```

Request: `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| file | File | CSV, XLSX, or XLS file |
| batch_id | String | Optional batch identifier |

The API returns ingestion statistics, validation results, classification information, and batch details.

### Entity Resolution

Endpoint:

```text
POST /api/business-intelligence/entity-resolution
```

Request: `multipart/form-data`

| Field | Type | Description |
|---|---|---|
| dataset_a | File | First structured dataset |
| dataset_b | File | Second structured dataset |
| batch_id | String | Optional batch identifier |

The response includes matching summaries, automatic matches, unmatched records, and records requiring manual review.

### Batch Tracking

Example:

```text
GET /api/business-intelligence/batches/{batch_id}
```

Batch records support pagination:

```text
GET /api/business-intelligence/batches/{batch_id}/records?limit=20&offset=0
```

---

## Business Intelligence Features

### 1. Structured Data Ingestion

- CSV and Excel file support.
- Structured record loading.
- Required-column validation.
- Data normalization and cleaning.
- Missing-value handling.
- Duplicate detection.
- Type validation.

### 2. Entity Resolution

- Business name normalization.
- Address normalization.
- Phone-number normalization.
- Fuzzy matching using RapidFuzz.
- Match confidence scoring.
- Detection of conflicting attributes.
- Automatic matching and manual-review decisions.

### 3. Business Classification

- Rule-based category classification.
- Machine-learning fallback for uncertain cases.
- Confidence-based classification decisions.
- Manual-review handling for ambiguous or low-confidence records.

### 4. Database and Batch Processing

- SQLite persistence through SQLAlchemy.
- Raw and cleaned record storage.
- Classification results.
- Entity match records.
- Processing logs.
- Batch-level processing statistics.
- Record retrieval with pagination.

---

## Retrieval Evaluation

The RAG retrieval benchmark compares four retrieval strategies using:

- 60 unique queries.
- 14 documents.
- 46 document chunks.
- K values of 1, 3, 5, and 10.
- Source-level relevance judgments.

### Benchmark Results

| Metric | Semantic Search | BM25 | Hybrid RRF | Hybrid + Reranking |
|---|---:|---:|---:|---:|
| Precision@1 | 0.8833 | 0.9667 | 0.9667 | 0.9500 |
| Recall@3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| nDCG@3 | 0.9521 | 0.9815 | **0.9850** | 0.9802 |
| MRR | 0.9389 | 0.9806 | **0.9833** | 0.9750 |
| Average Latency | 1.0622s | 0.0004s | 0.9902s | 1.3215s |
| P95 Latency | 1.6137s | 0.0005s | 1.2900s | 1.7090s |

### Observations

- Hybrid RRF achieved the highest nDCG@3 and MRR in this benchmark.
- BM25 performed strongly and had the lowest measured query latency.
- Semantic search provided strong retrieval performance.
- Cross-Encoder reranking did not improve ranking metrics on this particular dataset.
- Reranking introduced additional latency.

Latency measurements are not perfectly equivalent: semantic and hybrid retrieval include embedding and vector-search operations, while BM25 does not require an embedding API call. BM25 index construction is excluded from the reported query latency.

These results describe the current evaluation dataset and should not be interpreted as a guarantee of performance on larger or different datasets.

Full benchmark report:

```text
backend/evaluation_reports/retrieval_comparison.json
```

---

## Business Intelligence Evaluation

The project includes separate evaluation modules for:

- Business classification.
- Entity resolution.
- Data quality.
- Database pipeline reconciliation.

### Current Controlled Evaluation Results

| Evaluation | Result |
|---|---:|
| Classification accuracy | 0.7143 |
| Classification macro F1 | 0.8143 |
| Classification manual-review rate | 28.57% |
| Entity resolution precision | 1.0000 |
| Entity resolution recall | 1.0000 |
| Entity resolution F1 | 1.0000 |
| Data quality F1 | 1.0000 |
| Database pipeline reconciliation | Passed |

**Evaluation context:** These Business Intelligence metrics come from small controlled or synthetic evaluation datasets. They demonstrate the implemented evaluation workflows and should not be interpreted as production-scale performance.

The classification benchmark contains 21 examples. The entity-resolution evaluation uses 12 controlled pairs. Data-quality and database results also use small test fixtures.

Reports are available in:

```text
backend/evaluation_reports/
```

---

## RAGAS Evaluation

A separate preliminary experiment was conducted to inspect answer quality.

| Evaluation | Result |
|---|---:|
| Relevant Answer Relevancy | 1.0000 |
| Irrelevant Answer Relevancy | 0.0804 |
| Unsupported Answer Faithfulness | 0.0000 |
| Custom Context Precision | 0.8333 |
| Custom Context Recall | 1.0000 |

This was a separate preliminary experiment using a smaller dataset, not the 60-query retrieval benchmark. It should not be treated as a comprehensive production answer-quality evaluation.

---

## Automated Testing

### Backend

Framework: Pytest.

The backend suite contains **113 automated tests**, covering:

- API endpoints and request validation.
- Search and streaming behavior.
- Cache hits and failure fallback.
- Retrieval metrics.
- Structured ingestion.
- Data cleaning and validation.
- Entity resolution.
- Business classification.
- Database operations.
- Batch processing.
- Evaluation workflows.
- Business Intelligence API integration.

Run the backend tests from the `backend` directory:

```powershell
python -m pytest tests -v
```

Latest local verification:

```text
113 passed, 0 failed
```

### Frontend

Framework: Vitest and React Testing Library.

Run frontend tests from the `frontend` directory:

```powershell
npm test
```

Latest local verification:

```text
5 passed, 0 failed
```

Build the frontend:

```powershell
npm run build
```

The production build completed successfully in local verification.

---

## Continuous Integration

GitHub Actions runs automated backend and frontend tests on pushes and pull requests targeting `main`.

The workflow includes:

- Python 3.12 setup.
- Backend dependency installation.
- Backend Pytest execution.
- Node.js 22 setup.
- Frontend dependency installation.
- Frontend Vitest execution.

Workflow configuration:

```text
.github/workflows/tests.yml
```

The workflow was successfully verified after the project upgrade.

---

## Limitations

- The retrieval benchmark uses a relatively small document collection and query dataset.
- Evaluation results may vary with different documents and query distributions.
- Cross-Encoder reranking adds computational overhead.
- Business Intelligence evaluation datasets are small and controlled.
- The query-routing layer provides basic routing functionality rather than a fully autonomous agent.
- Redis caching gracefully falls back when Redis is unavailable.
- The hosted free-tier environment may experience cold starts.
- Production-scale performance and classification generalization require broader real-world evaluation.

## Future Improvements

- Expand retrieval evaluation with larger and more diverse datasets.
- Improve query rewriting and routing.
- Evaluate entity resolution on larger real-world datasets.
- Improve classification generalization and confidence calibration.
- Add more comprehensive answer-quality and faithfulness evaluation.
- Improve observability and request-level performance monitoring.
- Expand manual-review workflows.
- Explore more advanced agentic retrieval workflows.

---

## Author

**Ujjaini Das**

B.Tech Computer Science and Engineering

GitHub: https://github.com/ujjaini-das

---

*Built as an end-to-end project exploring hybrid information retrieval, AI-powered question answering, structured data processing, entity resolution, and business intelligence.*