
from concurrent.futures import ThreadPoolExecutor

from app.storage.semantic_search import semantic_search
from app.storage.bm25_search import (
    build_bm25_index,
    bm25_search
)


def reciprocal_rank_fusion(
    semantic_results,
    keyword_results,
    k=60
):

    fused_scores = {}
    documents = {}

    result_lists = [
        semantic_results,
        keyword_results
    ]

    for result_list in result_lists:

        for rank, result in enumerate(result_list):

            metadata = result.payload["metadata"] if hasattr(result, "payload") else result["metadata"]

            document_id = (
                metadata["source"],
                metadata["chunk_index"]
            )

            if document_id not in fused_scores:
                fused_scores[document_id] = 0

            fused_scores[document_id] += 1 / (k + rank + 1)

            if hasattr(result, "payload"):
                documents[document_id] = {
                    "text": result.payload["text"],
                    "metadata": metadata
                }
            else:
                documents[document_id] = {
                    "text": result["text"],
                    "metadata": metadata
                }

    ranked_documents = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for document_id, score in ranked_documents:

        results.append({
            "text": documents[document_id]["text"],
            "metadata": documents[document_id]["metadata"],
            "rrf_score": score
        })

    return results


def hybrid_search(query, limit=5):

    bm25, chunks = build_bm25_index()

    with ThreadPoolExecutor(max_workers=2) as executor:

        semantic_future = executor.submit(
            semantic_search,
            query,
            limit
        )

        keyword_future = executor.submit(
            bm25_search,
            query,
            bm25,
            chunks,
            limit
        )

        semantic_results = semantic_future.result()
        keyword_results = keyword_future.result()

    return reciprocal_rank_fusion(
        semantic_results,
        keyword_results
    )[:limit]
