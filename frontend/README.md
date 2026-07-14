# Frontend

A Streamlit chat interface for the Support Assistant.

## Setup & Launch

> Requires [uv](https://docs.astral.sh/uv/getting-started/installation/). Install it with:
>
> ```bash
> curl -LsSf https://astral.sh/uv/install.sh | sh
> ```

```bash
cd frontend

# Install dependencies and start the app
uv run streamlit run app.py
```

`uv` will automatically create a virtual environment and install the dependencies declared in `pyproject.toml` on first run.

The app will open at **`http://localhost:8501`** (Streamlit default).

> **Note:** start the SIM service and chatbot backend before opening the browser — the frontend will show a connection error if it cannot reach `http://localhost:8000/chat`.

## Configuration

By default the frontend calls `http://localhost:8000/chat`. If you run your chatbot on a different port, edit the `CHATBOT_URL` constant at the top of `app.py`.
