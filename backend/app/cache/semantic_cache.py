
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

    query_embedding = generate_embeddings([query])[0]

    cached_items = redis_client.hgetall("semantic_rag_cache")

    for key, value in cached_items.items():

        cached_data = json.loads(value)

        cached_embedding = cached_data["embedding"]

        if len(cached_embedding) != len(query_embedding):
            continue

        cached_embedding = np.array(
            cached_embedding,
            dtype=np.float32
        )

        similarity = (
            query_embedding @ cached_embedding
            / (
                (query_embedding @ query_embedding) ** 0.5
                * (cached_embedding @ cached_embedding) ** 0.5
            )
        )

        if similarity >= SIMILARITY_THRESHOLD:
            print("Semantic cache HIT!")
            return cached_data["answer"]

    print("Semantic cache MISS!")
    return None


def save_semantic_cache(query, answer):

    query_embedding = generate_embeddings([query])[0]

    key = create_cache_key(query)

    data = {
        "query": query,
        "embedding": query_embedding.tolist(),
        "answer": answer
    }

    redis_client.hset(
        "semantic_rag_cache",
        key,
        json.dumps(data)
    )
