"""
Support Assistant — Streamlit Chat Frontend

This frontend connects to the chatbot backend and
renders a simple conversational UI.

The chatbot backend exposes:
    POST http://localhost:8000/chat
    Body:  { "message": "<user text>", "history": [...] }
    Reply: { "reply": "<assistant text>" }

Run with:
    streamlit run app.py
"""

import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CHATBOT_URL = "http://localhost:8000/chat"
PAGE_TITLE = "Support Assistant"

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------

st.set_page_config(page_title=PAGE_TITLE, page_icon="💬", layout="centered")

st.title("💬 Support Assistant")
st.caption("Ask me anything about our products and services.")

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages: list[dict] = []

# ---------------------------------------------------------------------------
# Render conversation history
# ---------------------------------------------------------------------------

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------------------------------------------------------------------
# Handle new user input
# ---------------------------------------------------------------------------

if prompt := st.chat_input("How can I help you today?"):
    # Append and render the user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call the chatbot backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                response = requests.post(
                    CHATBOT_URL,
                    json={
                        "message": prompt,
                        "history": st.session_state.messages[:-1],
                    },
                    timeout=60,
                )
                response.raise_for_status()
                reply = response.json()["reply"]

            except requests.exceptions.ConnectionError:
                reply = (
                    "⚠️ Could not reach the chatbot backend. "
                    "Make sure it is running on `http://localhost:8000`."
                )
            except requests.exceptions.Timeout:
                reply = "⚠️ The chatbot backend took too long to respond. Please try again."
            except Exception as exc:  # noqa: BLE001
                reply = f"⚠️ Unexpected error: {exc}"

        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
