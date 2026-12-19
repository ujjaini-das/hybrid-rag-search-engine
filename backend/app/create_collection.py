
from qdrant_client import QdrantClient, models

client = QdrantClient(
    url="http://localhost:6333"
)

collection_name = "technical_docs_day4"

if client.collection_exists(collection_name):
    client.delete_collection(collection_name)

client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(
        size=384,
        distance=models.Distance.COSINE
    )
)

print("Collection created successfully!")

print(client.get_collection(collection_name))
