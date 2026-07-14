# Chatbot Tests

This folder contains automated and manual tests for the chatbot system.

The tests validate:

- SIM service tool integration
- Support Assistant retrieval (chunked FAISS / RAG)
- Groq LLM tool-calling behavior

---

## Prerequisites

### Environment variables

Follow the instructions in [`README.md`](../README.md)

### Hugging Face login

The embedding model ( [`all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)) is downloaded from Hugging Face.

To avoid warnings and improve download stability:

```bash
hf auth login
```

Alternatively (Windows PowerShell):

```bash
setx HF_TOKEN "your_token_here"
```

---

## Run tests

Run all tests using module mode:

```bash
cd chatbot && uv run python -m tests.test_groq
cd chatbot && uv run python -m tests.test_sim_service_tool
cd chatbot && uv run python -m tests.test_forum_articles
```

---

## Test descriptions

### SIM service tool test

File: `test_sim_service_tool.py`

Checks:

- SIM PIN retrieval via tool calling
- Correct routing of SIM-related questions
- Tool execution flow

Example:

```bash
What is my PIN for 915482630?
```

---

### Forum articles retrieval test

File: `test_forum_articles.py`

Checks:

- Chunking and embedding of forum articles
- FAISS-based retrieval (RAG)
- Context injection into the LLM
- Response generation using retrieved chunks

Example:

```bash
How do I fix my Wi-Fi connection?
```

---

### Groq tool calling test

File: `test_groq.py`

Checks:

- Tool calling mechanism
- Multi-step function execution
- LLM response after tool results

Example:

```bash
What is 25 * 4 + 10?
```

---

## Notes

- SIM service must be running before executing SIM tests (see [`README.md`](../../sim-service/tests/README.md))
- First run may take longer due to model download
- SentenceTransformer model is cached locally after first execution
