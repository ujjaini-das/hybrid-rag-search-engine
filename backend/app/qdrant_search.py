
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

model = SentenceTransformer("all-MiniLM-L6-v2")

client = QdrantClient(
    url="http://localhost:6333"
)

collection_name = "technical_docs_day4"

query = "How can I create a backend API using Python?"

query_vector = model.encode(query).tolist()

results = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=3,
    with_payload=True
).points

print("Search Query:", query)
print("\nRelevant Documents:")

for result in results:
    print("\nTitle:", result.payload["title"])
    print("Content:", result.payload["content"])
    print("Source:", result.payload["source"])
    print("Similarity:", round(result.score, 4))
