
from sentence_transformers import CrossEncoder

model = None

def rerank_results(query, results, limit=5):
    global model

    if model is None:
        print("Loading reranker model...")
        model = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2",
            device="cpu"
        )

    pairs = [
        [query, result["text"]]
        for result in results
    ]

    scores = model.predict(pairs)

    ranked_results = []

    for index, result in enumerate(results):
        ranked_results.append({
            "text": result["text"],
            "metadata": result["metadata"],
            "rerank_score": float(scores[index])
        })

    ranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_results[:limit]
