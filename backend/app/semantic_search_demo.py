
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

documents = [
    "Python is a programming language.",
    "FastAPI is a web framework for Python.",
    "React is a JavaScript library.",
    "Machine learning allows computers to learn from data.",
    "Docker is used to package applications."
]

query = "How can I build a Python backend API?"

document_embeddings = model.encode(
    documents,
    convert_to_tensor=True
)

query_embedding = model.encode(
    query,
    convert_to_tensor=True
)

scores = util.cos_sim(
    query_embedding,
    document_embeddings
)[0]

results = sorted(
    zip(documents, scores.tolist()),
    key=lambda x: x[1],
    reverse=True
)

print("Search Query:", query)
print("\nSearch Results:")

for document, score in results:
    print(f"\nDocument: {document}")
    print(f"Similarity: {score:.4f}")

