
import os

from qdrant_client import QdrantClient

COLLECTION_NAME = "technical_docs_chunks"

local_client = QdrantClient(
    url="http://qdrant:6333",
    timeout=60
)

hosted_client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
    timeout=60
)

print("Checking local database...")

local_count = local_client.count(
    collection_name=COLLECTION_NAME,
    exact=True
).count

print("Local vectors:", local_count)

if local_count == 0:
    print("No local vectors found. Migration stopped.")
    raise SystemExit(1)

print("Reading local vectors...")

points, next_offset = local_client.scroll(
    collection_name=COLLECTION_NAME,
    limit=100,
    with_payload=True,
    with_vectors=True
)

if not points:
    print("No points retrieved. Migration stopped.")
    raise SystemExit(1)

print("Copying vectors to hosted Qdrant...")

hosted_client.upload_points(
    collection_name=COLLECTION_NAME,
    points=points,
    wait=True
)

hosted_count = hosted_client.count(
    collection_name=COLLECTION_NAME,
    exact=True
).count

print("Hosted vectors:", hosted_count)

if hosted_count == local_count:
    print("Migration successful!")
else:
    print("Migration count mismatch. Please investigate.")
