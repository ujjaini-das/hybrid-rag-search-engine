
from app.storage.semantic_search import semantic_search
from app.storage.bm25_search import build_bm25_index, bm25_search
from app.storage.hybrid_search import hybrid_search

query = input("Enter your search query: ")

print("\n========== SEMANTIC SEARCH ==========")

semantic_results = semantic_search(query, limit=3)

for index, result in enumerate(semantic_results):
    print("\nRank:", index + 1)
    print("Score:", round(result.score, 4))
    print("Text:", result.payload["text"][:300])

print("\n========== BM25 SEARCH ==========")

bm25, chunks = build_bm25_index()
keyword_results = bm25_search(query, bm25, chunks, limit=3)

for index, result in enumerate(keyword_results):
    print("\nRank:", index + 1)
    print("Score:", round(result["score"], 4))
    print("Text:", result["text"][:300])

print("\n========== HYBRID SEARCH ==========")

hybrid_results = hybrid_search(query, limit=3)

for index, result in enumerate(hybrid_results):
    print("\nRank:", index + 1)
    print("RRF Score:", round(result["rrf_score"], 6))
    print("Text:", result["text"][:300])
