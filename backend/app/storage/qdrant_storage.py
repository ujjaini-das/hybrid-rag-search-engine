
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)
from uuid import uuid5, NAMESPACE_DNS

import os

QDRANT_URL = os.getenv(
    "QDRANT_URL",
    "http://localhost:6333"
)

client = QdrantClient(url=QDRANT_URL)

COLLECTION_NAME = "technical_docs_chunks"

def create_collection():

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

    print("Collection is ready!")

def store_chunks(chunks, embeddings):

    points = []

    for index, chunk in enumerate(chunks):

        metadata = chunk["metadata"]

        point_id = str(
            uuid5(
                NAMESPACE_DNS,
                f'{metadata["source"]}_{metadata["chunk_index"]}'
            )
        )

        point = PointStruct(
            id=point_id,
            vector=embeddings[index].tolist(),
            payload={
                "text": chunk["text"],
                "metadata": metadata
            }
        )

        points.append(point)

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print("Chunks stored successfully!")

def get_collection_count():

    result = client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    )

    return result.count
