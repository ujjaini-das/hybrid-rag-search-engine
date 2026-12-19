
from app.storage.hybrid_search import hybrid_search
from app.storage.reranker import rerank_results


def reranked_hybrid_search(query, retrieve_limit=10, final_limit=5):

    hybrid_results = hybrid_search(
        query,
        limit=retrieve_limit
    )

    final_results = rerank_results(
        query,
        hybrid_results,
        limit=final_limit
    )

    return final_results
