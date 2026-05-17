import os
import numpy as np
from database import get_collection

TOP_K = int(os.getenv("TOP_K", 5))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.35))


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    a = np.array(vec_a)
    b = np.array(vec_b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


async def retrieve_top_k(query_embedding: list[float]) -> list[str]:
    collection = get_collection()
    cursor = collection.find({}, {"text": 1, "embedding": 1, "_id": 0})
    documents = await cursor.to_list(length=None)

    scored = []
    for doc in documents:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append((score, doc["text"]))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:TOP_K]

    relevant = [text for score, text in top if score >= SIMILARITY_THRESHOLD]
    return relevant
