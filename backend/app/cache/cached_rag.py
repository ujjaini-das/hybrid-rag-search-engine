
from app.cache.semantic_cache import (
    get_semantic_cache,
    save_semantic_cache
)

from app.llm.rag_pipeline import answer_question


def cached_answer_question(query):

    cached_answer = get_semantic_cache(query)

    if cached_answer is not None:
        return cached_answer

    result = answer_question(query)

    save_semantic_cache(
        query,
        result["answer"]
    )

    return result["answer"]
