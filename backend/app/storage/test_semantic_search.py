
from app.storage.semantic_search import (
    semantic_search,
    display_results
)

query = input("Enter your search query: ")

results = semantic_search(query, limit=5)

display_results(results)
