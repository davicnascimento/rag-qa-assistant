# Support Assistant — RAG + Tool Calling Chatbot

A conversational assistant that answers product/service questions using Retrieval-Augmented Generation over a knowledge base of support articles, and can also call external tools (e.g. account lookups) when a request needs live data rather than static docs.

## Overview

This project combines two capabilities behind a single conversational interface:

1. **Knowledge base Q&A** — RAG over a set of support articles, so the assistant answers grounded in real documentation instead of hallucinating.
2. **Live data retrieval via tool calling** — for requests that need account-specific or dynamic information (e.g. "what's my PIN?", "what's my order status?"), the assistant calls a backend service instead of relying on retrieved text.

The assistant decides, per message, whether to answer from the knowledge base, call a tool, or both — based on intent and conversation history.

## Architecture

```
frontend (Streamlit)
        │
        ▼
FastAPI /chat endpoint
        │
        ├── Routing layer  ──►  decides: RAG lookup, tool call, or plain chat
        │
        ├── RAG pipeline
        │     ├── Ingestion: HTML stripped from raw articles, chunked, embedded
        │     ├── Vector store: FAISS
        │     └── Retrieval: top-k chunks → passed to LLM as context
        │
        ├── Tool: account/credential lookup
        │     └── Calls backend REST API, formats input, handles not-found cases
        │
        └── LLM: Groq (llama-3.3-70b-versatile)
              └── Given a tool-calling schema + RAG context injection
```

## Design decisions

- **Framework:** Python + FastAPI for the backend.
- **LLM provider:** [Groq](https://groq.com), using `llama-3.3-70b-versatile` — chosen for its strong tool/function-calling support (needed to route between the RAG knowledge base and the account-lookup tool) and very fast inference on the free tier.
- **Retrieval strategy:** [Describe: chunk size/overlap, embedding model, top-k, any re-ranking.]
- **Categorization:** [Describe how you grouped/labeled articles for better retrieval, if applicable.]
- **Tool calling:** Used the LLM's native tool-calling rather than keyword triggers, so it can recognize intent even when phrased naturally (e.g. "I'm locked out of my account") and extract the needed identifiers from context.
- **Conversation history:** [Describe how history is used — passed directly to the LLM, summarized, used to resolve follow-up references, etc.]
- **Backend data layer:** [Describe how the tool's data is backed — mock dataset, database, external API.]

## Trade-offs & assumptions

- [e.g. "No authentication on account lookups — in production this would require verifying the requester's identity before returning sensitive data."]
- [e.g. "Used a lightweight in-memory vector store rather than a managed vector DB, given the small dataset size."]
- [e.g. "Assumed a 1:1 mapping between identifier and record; didn't handle multi-account cases."]

## Project structure

```
.
├── data/                  # knowledge base articles (CSV/JSON)
├── service/                # backend API for live/tool data
├── frontend/               # Streamlit chat UI
└── chatbot/                # RAG + tool-calling assistant
    ├── main.py              # FastAPI app, /chat endpoint
    ├── rag/                 # ingestion, embedding, retrieval
    └── tools/               # tool definitions + client
```

## Setup & running locally

### Prerequisites

This project uses [**uv**](https://docs.astral.sh/uv/) as the package manager. Install it once:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

You'll also need a free Groq API key (see below).

### 1. Get a Groq API key

1. Create a free account at [console.groq.com](https://console.groq.com) (Google or GitHub sign-in available).
2. In the sidebar, go to **API Keys** → **Create API Key**, and copy it — it's only shown once.
3. Add it to `chatbot/.env`:

```bash
# chatbot/.env
GROQ_API_KEY=gsk_your_key_here
```

The key is loaded with [`python-dotenv`](https://pypi.org/project/python-dotenv/) at startup.

### 2. Build the vector index (if not built on startup)

```bash
uv run python chatbot/rag/build_index.py
```

### 3. Run everything

Open three terminals:

```bash
# Terminal 1 — backend service (account/credential lookups)
cd service && uv run uvicorn main:app --port 8001 --reload

# Terminal 2 — chatbot backend
cd chatbot && uv run uvicorn main:app --port 8000 --reload

# Terminal 3 — frontend
cd frontend && uv run streamlit run app.py
```

Then open the Streamlit URL printed in terminal 3 (typically `http://localhost:8501`).

> **Note:** start the backend service and chatbot backend before opening the browser.

The chatbot backend is available at `http://localhost:8000/chat`, and the Streamlit UI connects to it automatically.

## Development

### Linting & formatting

The project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting, configured in `ruff.toml`.

```bash
# Install ruff
uv tool install ruff

# Check linting
uv tool run ruff check .

# Auto-fix safe issues
uv tool run ruff check --fix .

# Format
uv tool run ruff format .
```

### Pre-commit hooks

To run linting automatically on every commit:

```bash
pip install pre-commit
pre-commit install
```

Hooks are defined in `.pre-commit-config.yaml`.

## Example interactions

```
User: What's included in the premium plan?
Assistant: [RAG-grounded answer citing knowledge base content]

User: What's my account PIN?
Assistant: [Tool-call result, e.g. "Your PIN is 1234."]
```

## Testing
