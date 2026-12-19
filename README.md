\# Hybrid RAG \& Agentic Search Engine



An AI-powered document search and question-answering system that combines semantic retrieval, keyword-based search, hybrid ranking, cross-encoder reranking, and Large Language Models to generate context-aware answers from technical documents.



\## Overview



Traditional keyword search can miss relevant information when a user's query uses different wording from the documents.



This project implements a \*\*Hybrid Retrieval-Augmented Generation (RAG) pipeline\*\* that combines dense vector search and BM25 keyword retrieval to find relevant document chunks before generating answers using an LLM.



It also includes Redis-based caching, query routing, streaming responses, and an evaluation module.



\## Features



\- \*\*Hybrid Search:\*\* Combines semantic vector retrieval and BM25 keyword retrieval.

\- \*\*Reciprocal Rank Fusion:\*\* Merges results from multiple retrieval methods.

\- \*\*Cross-Encoder Reranking:\*\* Reorders retrieved documents based on query relevance.

\- \*\*RAG Pipeline:\*\* Generates answers using retrieved document context.

\- \*\*Source References:\*\* Returns source filenames and chunk information with answers.

\- \*\*Streaming Responses:\*\* Supports streaming answer generation.

\- \*\*Semantic Caching:\*\* Uses Redis to cache semantically similar queries.

\- \*\*Query Routing:\*\* Includes rule-based query routing.

\- \*\*Document Ingestion:\*\* Supports TXT, PDF, Markdown, and HTML files.

\- \*\*Search Dashboard:\*\* React-based interface for searching technical documentation.

\- \*\*Search History:\*\* Stores up to 50 successful searches in browser local storage.

\- \*\*Search Analytics:\*\* Displays search counts, unique queries, and retrieved source totals.

\- \*\*Evaluation:\*\* Includes Recall@K, RAGAS metrics, custom context metrics, and latency measurement.



\## System Architecture



```mermaid

flowchart TD

&#x20;   A\[User Query] --> B\[React Frontend]

&#x20;   B --> C\[FastAPI Backend]

&#x20;   C --> D\[Query Router]

&#x20;   D --> E\[Semantic Retrieval]

&#x20;   D --> F\[BM25 Keyword Retrieval]

&#x20;   E --> G\[Reciprocal Rank Fusion]

&#x20;   F --> G

&#x20;   G --> H\[Cross-Encoder Reranking]

&#x20;   H --> I\[Retrieved Context]

&#x20;   I --> J\[LLM - Groq]

&#x20;   J --> K\[Generated Answer]

&#x20;   K --> L\[Answer and Sources]

&#x20;   L --> B



&#x20;   M\[Redis Semantic Cache] -.-> C

&#x20;   N\[Qdrant Vector Database] -.-> E

```



\## Technology Stack



| Component | Technology |

|---|---|

| Frontend | React 19 |

| Frontend tooling | Vite |

| Backend | Python, FastAPI |

| LLM | Groq API |

| Embeddings | Sentence Transformers |

| Vector Database | Qdrant |

| Keyword Retrieval | BM25 |

| Hybrid Ranking | Reciprocal Rank Fusion |

| Reranking | Cross-Encoder |

| Caching | Redis |

| Evaluation | RAGAS and custom metrics |

| Containerization | Docker and Docker Compose |



\## Project Structure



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

│   ├── package.json

│   └── package-lock.json

│

├── docker-compose.yml

└── README.md

```



\## Getting Started



\### Prerequisites



Install the following:



\- Python 3.12

\- Node.js and npm

\- Docker Desktop

\- Groq API key



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd hybrid-rag-search

```



\### 2. Configure environment variables



Create a `.env` file inside the backend directory.



```env

GROQ\_API\_KEY=your\_groq\_api\_key

```



Never commit your actual API key.



\### 3. Start backend services



From the project root:



```bash

docker compose up --build -d

```



This starts:



\- FastAPI backend

\- Qdrant vector database

\- Redis cache



\### 4. Initialize the document collection



On a fresh Qdrant volume, initialize and populate the collection using the project's storage test module:



```bash

docker compose exec backend python -m app.storage.test\_qdrant\_storage

```



The sample document collection should contain four document chunks after successful initialization.



\### 5. Start the frontend



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Open:



```text

http://localhost:5173

```



\### 6. Access API documentation



Open:



```text

http://localhost:8000/docs

```



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | Backend welcome response |

| GET | `/health` | Health check |

| POST | `/api/search` | Search and generate an answer |

| POST | `/api/search/stream` | Stream an answer |



\### Search API Example



\*\*Request\*\*



```http

POST /api/search

Content-Type: application/json

```



```json

{

&#x20; "query": "What is FastAPI and how does it work?"

}

```



\*\*Response structure\*\*



```json

{

&#x20; "question": "What is FastAPI and how does it work?",

&#x20; "answer": "Generated answer based on retrieved context.",

&#x20; "sources": \[

&#x20;   {

&#x20;     "source\_id": 1,

&#x20;     "filename": "data/sample.txt",

&#x20;     "chunk\_index": 0

&#x20;   }

&#x20; ]

}

```



The actual number of returned sources depends on retrieval results.



\## Evaluation Results



The project includes a preliminary evaluation using a small corpus of four documents and four chunks.



| Metric | Result |

|---|---:|

| Average Recall@1 | 0.7500 |

| Average Recall@3 | 1.0000 |

| Average Recall@5 | 1.0000 |

| RAGAS Answer Relevancy — relevant answer | 1.0000 |

| RAGAS Answer Relevancy — irrelevant answer | 0.0804 |

| Custom Context Precision | 0.8333 |

| Custom Context Recall | 1.0000 |

| Single-run end-to-end latency | 1.74 seconds |



\### Evaluation Notes



\- RAGAS 0.4.4 was used for faithfulness and answer relevancy evaluation.

\- An intentionally unsupported answer received a faithfulness score of 0.0000.

\- Context precision and recall were calculated using custom exact-match metrics.

\- The latency result represents one test run, not an average or p95 measurement.

\- Recall@5 is not meaningful as a benchmark with only four available chunks.

\- A larger dataset and repeated experiments are required for reliable performance comparisons.



\## Current Limitations



\- The current evaluation corpus is small.

\- Query routing is rule-based rather than a fully autonomous agent.

\- Search history and analytics are stored locally in the browser.

\- The frontend currently uses a local backend URL.

\- Production-scale latency and retrieval quality have not yet been established.



\## Future Improvements



\- Expand the technical document dataset.

\- Implement more advanced agentic query planning.

\- Add document upload functionality.

\- Improve retrieval quality using larger evaluation datasets.

\- Add comprehensive automated testing.

\- Measure p50 and p95 latency across repeated experiments.

\- Add user authentication and persistent search history.

\- Improve deployment and production monitoring.



\## Author



Developed as an AI/ML and backend engineering portfolio project.



\*\*Project:\*\* Hybrid RAG \& Agentic Search Engine



\*\*Core Focus:\*\* Information Retrieval, RAG, LLM Integration, Backend Engineering, and Evaluation.

