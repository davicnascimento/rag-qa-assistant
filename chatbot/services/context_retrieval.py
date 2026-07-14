import numpy as np

from services.embeddings import get_chunks_and_index, get_embedder


def retrieve_context(query: str, top_k: int = 3) -> list[dict]:
    """Retrieve the most relevant context chunks for a given query using FAISS index."""
    chunks, index = get_chunks_and_index()
    embedder = get_embedder()
    
    if not chunks or index.ntotal == 0:
        return []

    query_embedding = embedder.encode([query], normalize_embeddings=True)
    query_embedding = np.asarray(query_embedding, dtype="float32")

    scores, indices = index.search(query_embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        chunk = chunks[idx].copy()
        chunk["score"] = float(score)
        results.append(chunk)

    return results
