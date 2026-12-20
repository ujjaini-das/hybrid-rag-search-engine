import os

from app.storage.hybrid_search import hybrid_search


def reranked_hybrid_search(query, retrieve_limit=10, final_limit=5):

    hybrid_results = hybrid_search(
        query,
        limit=retrieve_limit
    )

    enable_reranker = os.getenv(
        "ENABLE_RERANKER",
        "false"
    ).lower() == "true"

    if enable_reranker:
        from app.storage.reranker import rerank_results

        return rerank_results(
            query,
            hybrid_results,
            limit=final_limit
        )

    return hybrid_results[:final_limit]