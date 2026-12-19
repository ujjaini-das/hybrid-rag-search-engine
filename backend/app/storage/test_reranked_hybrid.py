
from app.storage.reranked_hybrid_search import reranked_hybrid_search

query = input("Enter your search query: ")

results = reranked_hybrid_search(
    query,
    retrieve_limit=10,
    final_limit=5
)

print("\n========== FINAL SEARCH RESULTS ==========")

if not results:
    print("No results found.")

for index, result in enumerate(results):

    print("\n-----------------------------")
    print("Rank:", index + 1)
    print("Rerank Score:", round(result["rerank_score"], 4))
    print("Text:", result["text"])
    print("Metadata:", result["metadata"])
