# Chatbot Backend — Support Assistant

This service implements a conversational assistant that combines:

- **Vector-based retrieval (semantic search)** over forum articles
- **Tool-based function calling** for SIM card credentials
- **LLM orchestration (Groq API)** to generate final responses

The system is designed as a lightweight Retrieval-Augmented Generation (RAG) pipeline with tool augmentation.

---

## 🧠 High-Level Architecture

The chatbot follows this execution flow:

```bash
User Question
↓
Chunking + Embedding
↓
FAISS Retrieval
↓
Prompt Construction (system + history + context)
↓
LLM Call
↓
Tool Call Execution (SIM Service) # if needed
↓
Final LLM Response
↓
API Response (/chat)
```

---

## 🔍 Core Capabilities

### 1. Knowledge Base Q&A (Forum Articles)

- Uses `data/forum_articles.csv`
- Articles are cleaned, split into overlapping chunks, and embedded using `SentenceTransformer` ([`all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2))
- Retrieval is performed using **FAISS** over chunk embeddings
- Top-k most relevant chunks are injected into the prompt as context

---

### 2. SIM Card Tool (Function Calling)

When users request:

- PIN
- PUK
- SIM status
- SIM owner information

The LLM triggers a tool call:

```bash
get_sim_credentials(phone_number)
```

This calls an external REST service:

```bash
GET http://localhost:8001/sim/{phone_number}/credentials
```

The tool result is then injected back into the conversation for final response generation.

---

## 🧩 End-to-End LLM Orchestration

The assistant implements a **multi-step orchestration loop**:

1. Build prompt:
   - System instructions
   - Trimmed conversation history
   - Retrieved context (if available)

2. First LLM call:
   - Model decides whether to respond directly or call a tool

3. Tool execution (if required):
   - Execute SIM service call
   - Append tool result to conversation

4. Second LLM call:
   - Generate final grounded response using tool + context

---

## ⚙️ Design Decisions

### 1. In-memory embedding cache

- Embeddings are computed once at startup (`init_retrieval`)
- Avoids recomputing embeddings per request
- Trade-off: higher memory usage for faster inference

---

### 2. Vector search instead of keyword search

- Replaced TF-IDF / keyword matching with dense embeddings
- Improves robustness to:
  - paraphrased questions
  - incomplete queries
  - semantic similarity

---

### 3. Chunk-based retrieval architecture

- Chunking improves retrieval quality for longer articles and multi-topic pages
- FAISS keeps search fast without needing an external vector database
- Chunk metadata is kept in memory alongside the index for simple deployment

---

### 4. Tool calling separation

- SIM logic is fully isolated as a tool function
- LLM decides when to call it
- Keeps orchestration clean and extensible

---

## 📊 Validation

The Support Assistant was validated through a combination of manual testing and scenario-based evaluation to ensure correct behavior across retrieval, tool usage, and end-to-end orchestration.

### 1. Retrieval (RAG) correctness

The retrieval pipeline was tested using a set of representative user queries to ensure:

- Relevant forum chunks are retrieved for domain-specific questions
- Irrelevant or off-topic queries do not inject misleading context
- Paraphrased questions still map to semantically relevant chunks

Top-k retrieved results were manually inspected for relevance during development.

### 2. Tool-calling correctness (SIM service)

The tool-calling mechanism was validated to ensure correct routing:

- Queries requesting PIN/PUK or SIM details correctly trigger the `get_sim_credentials` tool
- Non-SIM related queries do not trigger tool execution
- Tool responses are correctly injected into the final LLM response

### 3. End-to-end orchestration

Full conversation flows were tested to validate system integration:

- User query → retrieval → LLM reasoning → optional tool call → final response
- Ensures consistent behavior across multi-step execution paths
- Confirms that tool outputs are grounded in the final response

---

## 🔧 Environment Setup

Create a `.env` file in the project root with the following variables:

```bash
# Groq API
GROQ_API_KEY=gsk_your_api_key_here
GROQ_MODEL=model_to_be_used

# External SIM service
SIM_SERVICE_URL=http://localhost:8001
```

### Environment Variables

| Variable          | Description                                       |
| ----------------- | ------------------------------------------------- |
| `GROQ_API_KEY`    | API key used for LLM inference via the Groq API.  |
| `GROQ_MODEL`      | Model used for chat completion and tool calling.  |
| `SIM_SERVICE_URL` | Base URL of the external SIM credentials service. |

Ensure these variables are configured before starting the Support Assistant backend.

---

## 🚀 Setup

```bash
cd chatbot && uv run uvicorn main:app --port 8000 --reload
```

Full setup in [`DEVELOPMENT.md`](../DEVELOPMENT.md)

---

## 🧪 Testing

See [`tests/README.md`](tests/README.md)

---

## ⚠️ Notes

Hugging Face authentication (optional but recommended)

To avoid rate-limit warnings and improve download speed:

```bash
hf auth login
```
