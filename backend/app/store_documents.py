
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

model = SentenceTransformer("all-MiniLM-L6-v2")

client = QdrantClient(
    url="http://localhost:6333"
)

collection_name = "technical_docs_day4"

documents = [
    {
        "id": 1,
        "title": "Python Introduction",
        "content": "Python is a popular programming language.",
        "source": "Python Documentation"
    },
    {
        "id": 2,
        "title": "FastAPI Introduction",
        "content": "FastAPI is a modern framework for building Python APIs.",
        "source": "FastAPI Documentation"
    },
    {
        "id": 3,
        "title": "React Introduction",
        "content": "React is a JavaScript library for building user interfaces.",
        "source": "React Documentation"
    },
    {
        "id": 4,
        "title": "Machine Learning",
        "content": "Machine learning allows computers to learn from data.",
        "source": "ML Documentation"
    },
    {
        "id": 5,
        "title": "Docker Introduction",
        "content": "Docker packages applications into containers.",
        "source": "Docker Documentation"
    }
]

points = []

for document in documents:

    embedding = model.encode(
        document["content"]
    ).tolist()

    point = models.PointStruct(
        id=document["id"],
        vector=embedding,
        payload=document
    )

    points.append(point)

client.upsert(
    collection_name=collection_name,
    points=points
)

print("Documents stored successfully!")

print("Total documents:", len(points))
