
from app.storage.bm25_search import (
    build_bm25_index,
    bm25_search,
    display_bm25_results
)

bm25, chunks = build_bm25_index()

print("Total chunks indexed:", len(chunks))

query = input("\nEnter your search query: ")

results = bm25_search(
    query,
    bm25,
    chunks,
    limit=5
)

display_bm25_results(results)
