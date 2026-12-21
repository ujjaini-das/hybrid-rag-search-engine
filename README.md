# 🔎 Hybrid RAG & Agentic Search Engine

A full-stack Retrieval-Augmented Generation (RAG) application that combines semantic search, BM25 keyword search, Reciprocal Rank Fusion (RRF), optional Cross-Encoder reranking, and LLM-powered answer generation with source citations.

The project also includes a query-routing layer, streaming responses, Redis-based semantic caching with graceful fallback, and a retrieval evaluation dashboard.

## 🚀 Live Demo

- **Frontend:** https://hybrid-rag-search-engine-1.onrender.com
- **Backend API:** https://hybrid-rag-search-engine-6v2g.onrender.com
- **GitHub Repository:** https://github.com/ujjaini-das/hybrid-rag-search-engine

> **Note:** The backend is hosted on Render's free tier and may spin down after inactivity. The first request after inactivity can take longer while the service starts.

## 📸 Application Preview

The application provides a search interface where users can submit questions, receive generated answers, and inspect the retrieved source documents.

It also includes search history, analytics, and a retrieval benchmark dashboard.

## ✨ Features

### Hybrid Retrieval
- Semantic search using Gemini embeddings.
- Keyword search using BM25.
- Reciprocal Rank Fusion (RRF) to combine retrieval results.
- Optional Cross-Encoder reranking.
- Configurable retrieval limits.

### RAG Answer Generation
- Context-aware answer generation using Groq.
- Source-aware responses.
- Retrieved document chunks displayed alongside answers.
- Source citations in generated responses.

### Query Routing
- Basic query-routing logic to direct queries through the search pipeline.
- Integration with the RAG answer-generation workflow.

### Semantic Caching
- Redis-based semantic caching.
- Stores generated answers and their sources.
- Returns cached results when a suitable cached query is available.
- Gracefully bypasses caching when Redis is unavailable.

### Streaming
- Streaming search endpoint for incremental response delivery.

### Evaluation Dashboard
- Retrieval benchmark results for 60 queries.
- Comparison of semantic, BM25, hybrid, and reranked retrieval.
- Precision@K, Recall@K, nDCG@K, MRR, and latency metrics.
- Search analytics and history.

### Document Processing
- Supports TXT, Markdown, PDF, and HTML documents.
- Document chunking with configurable chunk size and overlap.
- Embedding generation and vector storage.

## 🏗️ Architecture

```mermaid
flowchart TD
    A[User Query] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D{Redis Cache Available?}
    D -->|Cache hit| N[Cached Answer with Sources]
    D -->|Cache miss or unavailable| E[Query Routing]

    E --> F[Semantic Search]
    E --> G[BM25 Keyword Search]

    F --> H[Gemini Query Embedding]
    H --> I[Qdrant Vector Search]

    I --> J[Reciprocal Rank Fusion]
    G --> J

    J --> K[Optional Cross-Encoder Reranking]
    K --> L[Context Construction]
    L --> M[Groq LLM]
    M --> O[Answer with Source Citations]

    O -. Save result when Redis is available .-> D
    N --> P[Return Response to Frontend]
    O --> P

    Q[Technical Documents] --> R[Document Loading and Chunking]
    R --> S[Gemini Document Embeddings]
    S --> I
```

## 🛠️ Tech Stack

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
| Evaluation | Custom retrieval metrics, RAGAS |
| Testing | Pytest, Vitest, React Testing Library |
| CI/CD | GitHub Actions |
| Deployment | Render |

## 📂 Project Structure

```text
hybrid-rag-search-engine/
│
├── backend/
│   ├── app/
│   │   ├── cache/
│   │   ├── embeddings/
│   │   ├── evaluation/
│   │   ├── llm/
│   │   ├── routes/
│   │   ├── search/
│   │   └── storage/
│   │
│   ├── data/
│   ├── evaluation_reports/
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── docker-compose.yml
└── README.md
```

## ⚙️ Getting Started

### Prerequisites

Install the following:

- Python 3.12
- Node.js and npm
- Docker Desktop
- Gemini API key
- Groq API key
- Qdrant instance or local Qdrant through Docker Compose
- Redis instance or local Redis through Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/ujjaini-das/hybrid-rag-search-engine.git

cd hybrid-rag-search-engine
```

### 2. Configure Backend Environment Variables

Navigate to the backend directory:

```bash
cd backend
```

Create a `.env` file in the backend directory.

Add the following configuration:

```env
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key

QDRANT_URL=http://qdrant:6333
QDRANT_API_KEY=

REDIS_URL=redis://redis:6379
```

Replace the placeholder API keys with your own credentials.

**Important:** These Qdrant and Redis URLs use the Docker Compose service names. They are appropriate when running the backend inside Docker Compose.

When using a hosted Qdrant instance, configure `QDRANT_URL` and `QDRANT_API_KEY` with the values provided by your Qdrant hosting provider.

Do not commit your `.env` file or expose API keys in your repository.

### 3. Start Backend Services with Docker

From the project root directory:

```bash
docker compose up --build -d
```

This starts:

- FastAPI backend
- Qdrant
- Redis

Check the running containers:

```bash
docker compose ps
```

### 4. Initialize Qdrant and Ingest Documents

Run the Qdrant storage initialization module:

```bash
docker compose exec backend python -m app.storage.test_qdrant_storage
```

This process loads the documents from the data directory, creates chunks, generates embeddings, initializes the Qdrant collection, and stores the document vectors.

The process requires a valid Gemini API key and a reachable Qdrant instance.

### 5. Start the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Before starting Vite, create a `.env.local` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Open the application:

```text
http://localhost:5173
```

The frontend communicates with the FastAPI backend running on port 8000.

### Running the Backend Without Docker

If you prefer to run FastAPI directly on your local machine, create and activate a Python virtual environment from the backend directory.

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

For a locally hosted setup, use:

```env
QDRANT_URL=http://localhost:6333
REDIS_HOST=localhost
REDIS_PORT=6379
```

Alternatively, configure Redis using:

```env
REDIS_URL=redis://localhost:6379
```

Start the backend:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Make sure Qdrant and Redis are running and reachable before using their respective features.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Backend health check |
| POST | `/api/search` | Search and generate a RAG answer |
| POST | `/api/search/stream` | Stream a search response |
| GET | `/api/evaluation` | Retrieve evaluation report |

### Example Search Request

```http
POST /api/search
Content-Type: application/json
```

Request body:

```json
{
  "query": "How does FastAPI work?"
}
```

The response contains the generated answer and retrieved source information.

## 📊 Retrieval Evaluation

The retrieval benchmark compares four retrieval strategies using a dataset of:

- **60 unique queries**
- **14 documents**
- **46 document chunks**
- **K values:** 1, 3, 5, and 10

The evaluation uses source-level relevance judgments.

### Benchmark Results

| Metric | Semantic Search | BM25 | Hybrid RRF | Hybrid + Reranking |
|---|---:|---:|---:|---:|
| Precision@1 | 0.8833 | 0.9667 | 0.9667 | 0.9500 |
| Recall@3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| nDCG@3 | 0.9521 | 0.9815 | **0.9850** | 0.9802 |
| MRR | 0.9389 | 0.9806 | **0.9833** | 0.9750 |
| Average Latency | 1.0622s | 0.0004s | 0.9902s | 1.3215s |
| p95 Latency | 1.6137s | 0.0005s | 1.2900s | 1.7090s |

### Key Observations

- Hybrid RRF achieved the highest nDCG@3 and MRR on this evaluation dataset.
- BM25 performed strongly on the evaluated queries and had the lowest measured retrieval latency.
- Semantic search provided strong retrieval performance.
- Cross-Encoder reranking did not improve the measured ranking metrics on this particular dataset.
- The reranking stage also introduced additional latency.

**Latency interpretation:** These measurements are not a perfectly equivalent comparison. Semantic and hybrid retrieval include embedding and vector-search operations, while BM25 does not require an embedding API call. BM25 index construction is excluded from the reported query latency. Cross-Encoder model loading may be included in its first query.

These results describe the current evaluation dataset and should not be interpreted as a guarantee of performance on every document collection or query distribution.

The complete benchmark report is available at:

```text
backend/evaluation_reports/retrieval_comparison.json
```

## 🧪 RAGAS Evaluation

RAGAS and additional custom checks were used in a separate preliminary experiment to inspect answer quality.

| Evaluation | Result |
|---|---:|
| Relevant Answer Relevancy | 1.0000 |
| Irrelevant Answer Relevancy | 0.0804 |
| Unsupported Answer Faithfulness | 0.0000 |
| Custom Context Precision | 0.8333 |
| Custom Context Recall | 1.0000 |

The results demonstrate that the evaluation setup can distinguish relevant from irrelevant answers and identify an unsupported answer.

**Note:** This was a separate preliminary experiment using a smaller dataset. It is not the same experiment as the 60-query retrieval benchmark. These results should not be treated as a comprehensive evaluation of production answer quality.

## 🧪 Testing

The project includes automated backend and frontend tests.

### Backend Tests

Framework: Pytest

**23 automated tests** covering:

- Retrieval metric calculations.
- Precision@K, Recall@K, MRR, and nDCG@K.
- API health and endpoint responses.
- Search success and error handling.
- Streaming search behavior.
- Semantic cache hits.
- Redis unavailable fallback.
- Cache read and write failures.

Run backend tests:

```bash
cd backend

python -m pytest tests -v
```

### Frontend Tests

Framework: Vitest and React Testing Library

**5 automated tests** covering:

- Dashboard rendering.
- Evaluation data loading.
- Search suggestion behavior.
- Successful search results and source display.
- Failed search error handling.

Run frontend tests:

```bash
cd frontend

npm test
```

### Frontend Production Build

```bash
npm run build
```

## 🔄 Continuous Integration

GitHub Actions runs backend and frontend tests automatically on pushes and pull requests targeting the `main` branch.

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

## 🌐 Deployment

The application is deployed using Render.

| Component | Deployment |
|---|---|
| Frontend | Render Static Site |
| Backend | Render Web Service |
| Vector Database | Hosted Qdrant |
| LLM | Groq |
| Embeddings | Gemini |

### Production Configuration

The deployed backend uses Gemini embeddings to reduce memory consumption and avoid the heavier local embedding model requirements.

The Cross-Encoder reranker is optional and disabled by default to reduce memory usage on the free hosting environment.

**Redis production status:** Redis semantic caching is implemented and tested locally. However, a `REDIS_URL` is not currently configured in the deployed Render backend. Therefore, production requests bypass Redis and use the regular RAG pipeline. Redis caching should not be considered active in the live deployment.

The frontend uses the deployed backend URL through the `VITE_API_BASE_URL` environment variable.

## ⚠️ Limitations

- The retrieval benchmark currently uses a relatively small document collection and query dataset.
- Benchmark results may vary with different datasets and query distributions.
- Cross-Encoder reranking adds computational overhead.
- The free hosting environment may experience cold starts.
- Redis caching is not enabled in the current production deployment.
- The query-routing layer provides basic routing functionality rather than a fully autonomous agent.
- RAGAS results are preliminary and require a larger evaluation dataset for stronger conclusions.

## 🔮 Future Improvements

- Expand the evaluation dataset with more diverse queries and documents.
- Improve query rewriting and routing.
- Evaluate retrieval performance on larger document collections.
- Add more robust answer-quality and faithfulness evaluation.
- Enable and verify Redis caching in production when a suitable Redis service is available.
- Improve observability and request-level performance monitoring.
- Explore more advanced agentic retrieval workflows.

## 👩‍💻 Author

**Ujjaini Das**

B.Tech Computer Science and Engineering

GitHub: https://github.com/ujjaini-das

---

⭐ If you find this project interesting, consider giving the repository a star!