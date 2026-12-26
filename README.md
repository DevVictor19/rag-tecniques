# RAG Techniques

A FastAPI application that compares two RAG (Retrieval-Augmented Generation) approaches over PDFs: **Naive RAG** and **Advanced RAG**. It includes observability with Langfuse and automated experiments evaluated with an LLM-as-a-judge.

## Techniques

| | Naive RAG | Advanced RAG |
|---|---|---|
| Query rewriting | ❌ | ✅ (Gemini) |
| Search | Dense vector | Hybrid (dense + BM25 sparse) |
| Reranking | ❌ | ✅ `BAAI/bge-reranker-v2-m3` cross-encoder |
| Retrieval | top-k | top-20 → rerank → top-5 |

Both use `gemini-embedding-001` embeddings, Qdrant as the vector store, and Gemini to generate the final answer.

## Stack

- Python 3.13, FastAPI, Uvicorn
- LangChain (Google GenAI, Qdrant, HuggingFace, FastEmbed)
- Qdrant (vector store)
- Langfuse (tracing and experiments)
- pytest, ruff

## Project structure

```
src/app/
├── main.py                  # FastAPI app
├── core/                    # Settings and Langfuse client
├── routes/                  # health, upload, query
├── schemas/                 # Pydantic models
└── services/
    ├── chunking.py          # PDF -> chunks (1000 chars, 200 overlap)
    ├── naive_rag_store.py
    ├── advanced_rag_store.py
    └── chat.py              # Answer generation from retrieved context
experiments/                 # Langfuse experiments (naive vs advanced)
├── datasets/                # Test scenarios
└── evaluators/              # LLM judge
```

## Prerequisites

- Python 3.13
- Docker and Docker Compose
- Google API key (Gemini)

## Configuration

```bash
cp .env.example .env
```

Fill in the `.env` file:

| Variable | Description |
|---|---|
| `GOOGLE_API_KEY` | Google Gemini API key |
| `QDRANT_URL` | Qdrant URL (default `http://localhost:6333`) |
| `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` | Langfuse project credentials |
| `LANGFUSE_BASE_URL` | Langfuse URL (default `http://localhost:3000`) |

## Running

```bash
make install        # creates .venv and installs dependencies (use `make dev` to include dev ones)
make infra-up       # starts Qdrant and Langfuse
make run            # starts the API at http://localhost:8000
```

## Useful URLs

| Service | URL |
|---|---|
| API docs (Swagger) | http://localhost:8000/docs |
| Qdrant dashboard (collections) | http://localhost:6333/dashboard#/collections |
| Langfuse UI | http://localhost:3000 |

## Endpoints

| Method | Route | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/upload` | Uploads a PDF; it is split into chunks and indexed in both stores |
| POST | `/query` | Queries using `rag_type` = `naive_rag` or `advanced_rag` |

Examples:

```bash
curl -X POST http://localhost:8000/upload -F "file=@experiments/docs/example.pdf"

curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Your question", "rag_type": "advanced_rag"}'
```

The response contains `response` (generated answer) and `references` (the chunks used, with metadata).

## Experiments

Compare both techniques using a scenario dataset and an LLM judge evaluator. Results are available in the Langfuse UI.

```bash
make experiment NAME=naive_rag_experiment
make experiment NAME=advanced_rag_experiment
make experiments    # runs all
```

> Upload the example PDF before running the experiments.

## Commands

```bash
make test           # run tests
make lint           # ruff check --fix
make format         # ruff format
make clean          # remove venv and caches
make infra-down     # stop infrastructure
```

Run `make help` for the full list.
