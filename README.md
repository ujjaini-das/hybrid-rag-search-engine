# 🔎 Hybrid RAG & Agentic Search Engine

**An AI-powered technical knowledge retrieval system combining semantic search, BM25 keyword retrieval, Reciprocal Rank Fusion, and Large Language Models to deliver context-aware answers with source citations.**

<p align="center">

  [🚀 Live Demo](https://hybrid-rag-search-engine-1.onrender.com) · [📂 GitHub Repository](https://github.com/ujjaini-das/hybrid-rag-search-engine) · [⚡ Backend API](https://hybrid-rag-search-engine-6v2g.onrender.com)

</p>

---

## 🖥️ Application Preview

### Homepage

![Hybrid RAG Search Engine Homepage](screenshots/homepage.png)

### AI-Powered Search Results

![Search Results with AI-generated answers and retrieved sources](screenshots/search-results.png)

---

## ✨ Overview

Traditional keyword-based search often struggles to understand the meaning behind a user's query.

The **Hybrid RAG & Agentic Search Engine** addresses this problem by combining semantic vector search with BM25 keyword retrieval to identify relevant information from technical documents.

Retrieved results are combined using Reciprocal Rank Fusion (RRF) and passed to a Large Language Model (LLM), which generates answers grounded in the retrieved context.

The system also includes Redis-based caching, rule-based query routing, optional cross-encoder reranking, streaming responses, and retrieval evaluation.

## 🚀 Key Features

| Feature | Description |
|---|---|
| 🔍 Hybrid Search | Combines semantic vector retrieval and BM25 keyword search. |
| 🧠 Semantic Retrieval | Uses Gemini embeddings to understand query meaning. |
| ⚡ Reciprocal Rank Fusion | Combines rankings from multiple retrieval methods. |
| 🎯 Cross-Encoder Reranking | Supports optional relevance-based reranking. |
| 🤖 RAG Pipeline | Generates context-aware answers using Groq. |
| 📚 Source Citations | Returns source filenames and chunk information. |
| 💾 Semantic Caching | Uses Redis to cache semantically similar queries. |
| 🔀 Query Routing | Implements rule-based query routing. |
| 📄 Document Processing | Supports PDF, TXT, Markdown, and HTML documents. |
| 🌊 Streaming API | Supports streaming search responses. |
| 📊 Search Analytics | Displays search statistics and retrieved source information. |
| 📈 Evaluation | Includes Recall@K, RAGAS, context metrics, and latency measurement. |

## 🏗️ System Architecture

The system follows a hybrid Retrieval-Augmented Generation architecture.

```mermaid
flowchart TD
    A[User Query] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Query Routing]
    D --> E[Semantic Search]
    D --> F[BM25 Keyword Search]
    E --> G[Qdrant Vector Database]
    F --> H[Keyword Results]
    G --> I[Reciprocal Rank Fusion]
    H --> I
    I --> J[Optional Cross-Encoder Reranking]
    J --> K[Context Construction]
    K --> L[Groq LLM]
    L --> M[Answer with Source Citations]
    M --> B
    C <--> N[Redis Cache]
    O[Technical Documents] --> P[Document Loading and Chunking]
    P --> Q[Gemini Embeddings]
    Q --> G
```

### Retrieval Workflow

1. The user submits a technical question through the React interface.
2. FastAPI receives and processes the query.
3. Gemini generates the query embedding.
4. Semantic retrieval searches Qdrant.
5. BM25 performs keyword-based retrieval.
6. Reciprocal Rank Fusion combines the retrieval results.
7. Optional cross-encoder reranking improves result ordering.
8. Retrieved chunks are assembled into context.
9. Groq generates an answer using the retrieved context.
10. The API returns the answer and source references.

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite |
| Backend | Python 3.12, FastAPI |
| LLM | Groq API |
| Embeddings | Google Gemini Embeddings API |
| Embedding Model | `gemini-embedding-001` |
| Vector Database | Qdrant |
| Keyword Retrieval | BM25 |
| Hybrid Ranking | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| Caching | Redis |
| Evaluation | RAGAS, Custom Metrics |
| Containerization | Docker, Docker Compose |
| Deployment | Render |

## 📁 Project Structure

```text
hybrid-rag-search/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── cache/
│   │   ├── embeddings/
│   │   ├── evaluation/
│   │   ├── ingestion/
│   │   ├── llm/
│   │   ├── routes/
│   │   └── storage/
│   │
│   ├── data/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── package-lock.json
│
├── screenshots/
│   ├── homepage.png
│   └── search-results.png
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
- Groq API key
- Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/ujjaini-das/hybrid-rag-search-engine.git

cd hybrid-rag-search
```

### 2. Configure Environment Variables

Create a `.env` file inside the `backend` directory.

```env
GROQ_API_KEY=your_groq_api_key

GEMINI_API_KEY=your_gemini_api_key

QDRANT_URL=http://qdrant:6333

QDRANT_API_KEY=
```

For a local Docker setup, the Qdrant URL points to the Qdrant service in Docker Compose.

Never commit actual API keys or credentials to GitHub.

### 3. Start Backend Services

From the project root:

```bash
docker compose up --build -d
```

This starts:

- FastAPI backend
- Qdrant vector database
- Redis cache

### 4. Initialize the Document Collection

Run:

```bash
docker compose exec backend python -m app.storage.test_qdrant_storage
```

This processes the sample documents, generates embeddings, and stores the resulting vectors in Qdrant.

The sample collection currently contains four document chunks.

### 5. Start the Frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Create or configure `frontend/.env.local`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Open the application:

**http://localhost:5173**

### 6. Access API Documentation

FastAPI provides interactive API documentation at:

**http://localhost:8000/docs**

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome response |
| GET | `/health` | Health check |
| POST | `/api/search` | Retrieve documents and generate an answer |
| POST | `/api/search/stream` | Stream search responses |

### Search API Example

**Request**

```http
POST /api/search
Content-Type: application/json
```

```json
{
  "query": "What is FastAPI and how does it work?"
}
```

**Example Response**

```json
{
  "question": "What is FastAPI and how does it work?",
  "answer": "FastAPI is a modern Python web framework...",
  "sources": [
    {
      "source_id": 1,
      "filename": "data/sample.html",
      "chunk_index": 0
    }
  ]
}
```

The actual answer and number of sources depend on the retrieved context.

## 📊 Evaluation Results

The project includes preliminary retrieval and RAG evaluation using a small dataset of four documents and four chunks.

| Metric | Result |
|---|---:|
| Average Recall@1 | 0.7500 |
| Average Recall@3 | 1.0000 |
| Average Recall@5 | 1.0000 |
| Answer Relevancy — Relevant Answer | 1.0000 |
| Answer Relevancy — Irrelevant Answer | 0.0804 |
| Custom Context Precision | 0.8333 |
| Custom Context Recall | 1.0000 |
| Single-run End-to-End Latency | 1.74 seconds |

### Evaluation Methodology

- RAGAS 0.4.4 was used for answer relevancy and faithfulness evaluation.
- An intentionally unsupported answer received a faithfulness score of 0.0000.
- Context precision and recall were calculated using custom exact-match metrics.
- Latency represents one individual test run, not an average or p95 measurement.
- Recall@5 is not a meaningful benchmark with only four available chunks.

**Note:** These are preliminary experimental results, not production-scale performance benchmarks. Larger datasets and repeated experiments are required for reliable comparisons.

## ☁️ Deployment

The application is deployed using Render.

| Component | Deployment |
|---|---|
| Frontend | Render Static Site |
| Backend | Render Web Service |
| Vector Database | Hosted Qdrant |
| Embedding Generation | Gemini API |
| Answer Generation | Groq API |

**Live Application:** https://hybrid-rag-search-engine-1.onrender.com

**Backend API:** https://hybrid-rag-search-engine-6v2g.onrender.com

**API Documentation:** https://hybrid-rag-search-engine-6v2g.onrender.com/docs

The free backend instance may spin down after inactivity, causing a delay on the first request.

## ⚠️ Current Limitations

- Evaluation currently uses a small document collection.
- Query routing is rule-based rather than a fully autonomous agent.
- Cross-encoder reranking is optional and disabled by default.
- Search history and analytics are stored in browser local storage.
- Production-scale retrieval quality and latency have not yet been established.
- The free deployment may experience cold starts.

## 🔮 Future Improvements

- Expand the technical knowledge base.
- Implement more advanced agentic query planning.
- Add document upload and management.
- Improve retrieval quality using larger evaluation datasets.
- Introduce automated integration and unit testing.
- Measure p50 and p95 latency across repeated experiments.
- Add user authentication and persistent search history.
- Improve monitoring and production observability.

## 👨‍💻 Author

Developed as an AI/ML and backend engineering portfolio project.

**Project:** Hybrid RAG & Agentic Search Engine

**Core Focus:** Information Retrieval · Retrieval-Augmented Generation · LLM Integration · Backend Engineering · Evaluation

---

⭐ If you find this project interesting, consider giving the repository a star!
