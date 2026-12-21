
import hashlib
import json
import numpy as np

from app.cache.redis_client import redis_client
from app.embeddings.embedding_generator import generate_embeddings


SIMILARITY_THRESHOLD = 0.90


def create_cache_key(query):
    return "rag_cache:" + hashlib.sha256(
        query.lower().strip().encode()
    ).hexdigest()


def get_semantic_cache(query):
    query_embedding = np.array(
        generate_embeddings([query])[0],
        dtype=np.float32
    )

    cached_items = redis_client.hgetall("semantic_rag_cache")

    for key, value in cached_items.items():
        cached_data = json.loads(value)

        cached_embedding = np.array(
            cached_data["embedding"],
            dtype=np.float32
        )

        if len(cached_embedding) != len(query_embedding):
            continue

        query_norm = np.linalg.norm(query_embedding)
        cached_norm = np.linalg.norm(cached_embedding)

        if query_norm == 0 or cached_norm == 0:
            continue

        similarity = np.dot(
            query_embedding,
            cached_embedding
        ) / (query_norm * cached_norm)

        if similarity >= SIMILARITY_THRESHOLD:
            cached_result = cached_data.get("result")

            if isinstance(cached_result, dict):
                print("Semantic cache HIT!")
                return cached_result

    print("Semantic cache MISS!")
    return None


def save_semantic_cache(query, result):
    query_embedding = generate_embeddings([query])[0]

    key = create_cache_key(query)

    data = {
        "query": query,
        "embedding": np.asarray(
            query_embedding,
            dtype=np.float32
        ).tolist(),
        "result": result
    }

    redis_client.hset(
        "semantic_rag_cache",
        key,
        json.dumps(data)
    )

