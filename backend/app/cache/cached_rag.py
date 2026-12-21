
from app.cache.semantic_cache import (
    get_semantic_cache,
    save_semantic_cache
)

from app.cache.redis_client import check_redis_connection
from app.llm.rag_pipeline import answer_question


def cached_answer_question(query):

    if not check_redis_connection():
        return answer_question(query)

    try:
        cached_result = get_semantic_cache(query)

        if cached_result is not None:
            return cached_result

    except Exception as error:
        print(f"Cache read failed: {error}")

    result = answer_question(query)

    try:
        save_semantic_cache(
            query,
            result
        )

    except Exception as error:
        print(f"Cache write failed: {error}")

    return result
