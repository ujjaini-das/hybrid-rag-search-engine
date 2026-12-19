
from app.embeddings.embedding_generator import generate_embeddings
from app.storage.qdrant_storage import client, COLLECTION_NAME

def semantic_search(query, limit=5):

    query_embedding = generate_embeddings([query])[0]

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=limit,
        with_payload=True
    )

    return results.points


def display_results(results):

    if not results:
        print("No results found.")
        return

    for index, result in enumerate(results):

        payload = result.payload

        print("\n-----------------------------")
        print("Result:", index + 1)
        print("Similarity Score:", round(result.score, 4))
        print("Text:", payload["text"])
        print("Metadata:", payload["metadata"])
