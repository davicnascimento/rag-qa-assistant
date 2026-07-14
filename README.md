# Support Assistant — RAG + Tool Calling Chatbot

Support Assistant answers telecom support questions using retrieval-augmented generation over forum articles and can call an external SIM service when a request needs live account data.

## Overview

This project combines two capabilities behind a single conversational interface:

1. **Knowledge base Q&A** - chunked RAG over support articles, so the assistant answers grounded in real documentation instead of hallucinating.
2. **Live data retrieval via tool calling** - for requests that need SIM-specific or dynamic information (for example PIN, PUK, or status), the assistant calls a backend service instead of relying on retrieved text.

The assistant decides per message whether to answer from the knowledge base, call a tool, or do both based on intent and conversation history.

## UI Preview

![Support Assistant UI](chatbot/images/ui.png)

## Architecture

```text
User question
        │
        ▼
FastAPI /chat endpoint
        │
        ├── Retrieval pipeline
        │     ├── Load forum articles from CSV
        │     ├── Clean text and split into overlapping chunks
        │     ├── Embed chunks with SentenceTransformer
        │     └── Store/search chunk vectors with FAISS
        │
        ├── Tool calling
        │     └── Calls the SIM service when the user asks for PIN, PUK, status, or owner data
        │
        └── LLM orchestration
              └── Groq model receives conversation history, retrieved chunks, and optional tool results
```

## Design decisions

- **Framework:** Python + FastAPI for the backend.
- **LLM provider:** [Groq](https://groq.com), using `openai/gpt-oss-120b` by default in the current codebase.
- **Retrieval strategy:** forum articles are cleaned, split into overlapping character chunks, embedded with `all-MiniLM-L6-v2`, and searched with FAISS using normalized vectors and inner product search.
- **Categorization:** each chunk keeps the original article title and sub-category so the prompt can preserve source metadata.
- **Tool calling:** the assistant uses the LLM's native tool-calling rather than keyword triggers, so it can recognize intent even when phrased naturally.
- **Conversation history:** the last messages are passed directly to the LLM, trimmed to keep the prompt small.
- **Backend data layer:** the knowledge base is a local CSV file and the live-data tool is backed by the external SIM service.

## Trade-offs & assumptions

- The retrieval index is kept in memory at startup for simplicity.
- FAISS is used locally rather than a managed vector database because the corpus is small and fixed.
- Chunking is character-based right now; token-based chunking would be a later refinement if retrieval quality needs improvement.
- The SIM service is assumed to be available when tool calls are needed.

## Project structure

```text
.
├── chatbot/
│   ├── main.py
│   ├── services/
│   │   ├── embeddings.py
│   │   ├── context_retrieval.py
│   │   ├── chat_service.py
│   │   └── ...
│   └── tests/
├── sim-service/
└── frontend/
```

## Setup & running locally

### Prerequisites

This project uses [uv](https://docs.astral.sh/uv/) as the package manager.

### 1. Configure the environment

Create `chatbot/.env` with at least:

```bash
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=openai/gpt-oss-120b
SIM_SERVICE_URL=http://localhost:8001
```

### 2. Install dependencies

From `chatbot/`:

```bash
uv sync
```

### 3. Run the services

Open two or three terminals:

```bash
# Terminal 1 — SIM service
cd sim-service && uv run uvicorn main:app --port 8001 --reload

# Terminal 2 — chatbot backend
cd chatbot && uv run uvicorn main:app --port 8000 --reload

# Terminal 3 — frontend, if you want the UI
cd frontend && uv run streamlit run app.py
```

The chatbot backend is available at `http://localhost:8000/chat`.

## Development

### Linting & formatting

The project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting, configured in `ruff.toml`.

```bash
uv tool install ruff
uv tool run ruff check .
uv tool run ruff check --fix .
uv tool run ruff format .
```

## Example interactions

```text
User: What's included in the premium plan?
Assistant: [RAG-grounded answer citing support article chunks]

User: What's my SIM PIN?
Assistant: [Tool-call result, e.g. "Your PIN is 1234."]
```

## Testing

See [chatbot/tests/README.md](chatbot/tests/README.md) for test details.
