
from app.storage.hybrid_search import hybrid_search

query = input("Enter your search query: ")

results = hybrid_search(query, limit=5)

print("\n========== HYBRID SEARCH RESULTS ==========")

if not results:
    print("No results found.")

for index, result in enumerate(results):

    print("\n-----------------------------")
    print("Rank:", index + 1)
    print("RRF Score:", round(result["rrf_score"], 6))
    print("Text:", result["text"])
    print("Metadata:", result["metadata"])
