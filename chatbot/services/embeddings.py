import csv
import html
import os
import re
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

_EMBEDDER = None
_CHUNKS = None
_FAISS_INDEX = None

def init_retrieval(model_name: str = "all-MiniLM-L6-v2"):
    """
    Initializes the retrieval system by loading forum articles
    and precomputing their embedding index.
    """
    global _EMBEDDER, _CHUNKS, _FAISS_INDEX
    _EMBEDDER = SentenceTransformer(model_name)
    _CHUNKS, _FAISS_INDEX = build_index()


def get_embedder() -> SentenceTransformer:
    """Return the sentence transformer model for generating embeddings."""
    return _EMBEDDER


def get_chunks_and_index():
    """Return the precomputed chunks and FAISS index for retrieval."""
    return _CHUNKS, _FAISS_INDEX


def clean_text(text: str) -> str:
    """Remove HTML tags and normalize whitespace."""
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_forum_articles() -> list[dict]:
    """Load forum articles from the CSV file."""
    data_path = Path(__file__).resolve().parent.parent / "data" / "forum_articles.csv"
    articles = []
    with data_path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            articles.append(
                {
                    "title": row["title"],
                    "sub_category": row["sub_category"],
                    "content": clean_text(row["content"]),  # Clean content text
                }
            )
    return articles


def split_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into chunks of specified size with overlap."""
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= text_length:
            break
        start = max(0, end - overlap)

    return chunks


def build_index() -> tuple[list[dict], np.ndarray]:
    """Builds a FAISS index from the forum articles and returns the chunks and index."""
    articles = load_forum_articles()  # Load articles from CSV
    embedder = get_embedder()  # Get the embedding model
    
    # Create chunks for each article
    chunks = []
    for article_id, article in enumerate(articles):
        base_text = f"{article['title']}\n{article['sub_category']}\n{article['content']}"
        article_chunks = split_text(base_text)

        for chunk_id, chunk_text in enumerate(article_chunks):
            chunks.append(
                {
                    "article_id": article_id,
                    "chunk_id": chunk_id,
                    "title": article["title"],
                    "sub_category": article["sub_category"],
                    "content": chunk_text,
                }
            )

    texts = [chunk["content"] for chunk in chunks]
    
    if not texts:
        dim = embedder.get_sentence_embedding_dimension()
        index = faiss.IndexFlatIP(dim)
        return chunks, index
    
    embeddings = embedder.encode(texts, normalize_embeddings=True)
    embeddings = np.asarray(embeddings, dtype="float32")

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    return chunks, index
