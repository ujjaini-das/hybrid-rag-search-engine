
from app.storage.hybrid_search import hybrid_search
from app.storage.reranker import rerank_results

query = input("Enter your search query: ")

results = hybrid_search(query, limit=10)

reranked_results = rerank_results(
    query,
    results,
    limit=5
)

print("\n========== RERANKED RESULTS ==========")

for index, result in enumerate(reranked_results):

    print("\nRank:", index + 1)
    print("Rerank Score:", round(result["rerank_score"], 4))
    print("Text:", result["text"])
    print("Metadata:", result["metadata"])
