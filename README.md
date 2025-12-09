# AI Document Assistant

Full-stack reference implementation of an AI-powered document assistant that ingests PDFs/Office files with Docling, builds a LlamaIndex + PGVector retrieval layer, wraps it with an agentic workflow, and exposes it through a FastAPI backend plus a Streamlit demo UI.

## Features
- **Document ingestion pipeline**: Docling parsing, metadata/version tracking, chunk indexing backed by LlamaIndex + PGVector.
- **Agentic RAG chat**: Query rewriting, retrieval scoping, summarisation and grounded answers with citations.
- **Observability & evaluation**: Query event logging, offline eval pipeline with configurable datasets/metrics.
- **Streamlit frontend**: Upload manager, “Chat with documents”, evaluation dashboard calling the FastAPI API.
- **Production-ready scaffolding**: SQLAlchemy models, Pydantic schemas, structured logging, Docker & docker-compose for app + db.

## Project Structure
```
backend/
  app/
    api/v1/endpoints/        # FastAPI routers (documents, chat, eval, health)
    core/                    # Settings and logging
    db/                      # SQLAlchemy models, session helpers
    rag/                     # Doc ingestion/processing, indexing, retriever, agent
    eval/                    # Metrics + offline evaluation pipeline
    schemas/                 # Pydantic request/response models
    main.py                  # FastAPI application factory
  tests/                     # Pytest suite for docs + chat flows
frontend/
  streamlit_app/             # Streamlit multi-page app + API client
docker/
  Dockerfile.backend / frontend, docker-compose.yml
```

## Getting Started
1. **Install dependencies**
   ```bash
   pip install -e .
   ```
2. **Configure environment**
   ```bash
   cp .env.example .env
   # update DATABASE_URL, OPENAI_API_KEY, etc.
   ```
3. **Run services locally**
   ```bash
   uvicorn backend.app.main:app --reload
   streamlit run frontend/streamlit_app/app.py
   ```

## Docker
```bash
cd docker
docker compose up --build
```
This brings up PostgreSQL (with PGVector), the FastAPI backend on `:8000`, and the Streamlit UI on `:8501`.

## Testing
```bash
pytest
```
Uses SQLite + temporary storage paths, so it runs without Postgres.

## API Overview
- `POST /api/v1/documents/upload`: multipart upload → ingestion → parsing → indexing
- `GET /api/v1/documents`: list documents + versions
- `POST /api/v1/chat/query`: agentic RAG query with citations + telemetry
- `GET /api/v1/chat/{chat_session_id}/history`: prior turns
- `GET /api/v1/chat/events`: recent query events for observability
- `POST /api/v1/eval/run` / `GET /api/v1/eval/runs`: offline evaluation pipeline
- `GET /api/v1/health`: readiness probe

## Evaluation & Observability
- Query events capture user query, rewritten query, retrieved chunk IDs, latency, and answer text.
- Offline eval uses `backend/app/eval/sample_eval_dataset.json`, computing answer similarity, citation accuracy, and context recall.
- Streamlit dashboard visualises query telemetry and evaluation runs, and can trigger new eval jobs.

## Future Enhancements
- Multi-tenant auth (owner_id scoping, org RBAC)
- Async/background ingestion jobs
- Richer Docling chunk metadata (tables, figures)
- Advanced evaluation datasets + statistical dashboards