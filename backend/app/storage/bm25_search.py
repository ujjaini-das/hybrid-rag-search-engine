
import re
from functools import lru_cache
from rank_bm25 import BM25Okapi

from app.ingestion.batch_loader import load_all_documents
from app.ingestion.chunker import process_documents


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


@lru_cache(maxsize=1)
def build_bm25_index():

    print("Building BM25 index...")

    documents = load_all_documents("data")
    chunks = process_documents(documents)

    tokenized_chunks = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    bm25 = BM25Okapi(tokenized_chunks)

    print("BM25 index built successfully!")

    return bm25, chunks


def bm25_search(query, bm25, chunks, limit=5):

    tokenized_query = tokenize(query)
    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices[:limit]:

        results.append({
            "text": chunks[index]["text"],
            "metadata": chunks[index]["metadata"],
            "score": float(scores[index])
        })

    return results


def display_bm25_results(results):

    if not results:
        print("No matching documents found.")
        return

    for index, result in enumerate(results):

        print("\n-------------------------")
        print("Result:", index + 1)
        print("BM25 Score:", round(result["score"], 4))
        print("Text:", result["text"])
        print("Metadata:", result["metadata"])
