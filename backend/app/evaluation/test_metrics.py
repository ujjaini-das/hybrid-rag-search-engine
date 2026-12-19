
from app.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank
)

retrieved = ["doc1", "doc2", "doc3", "doc4", "doc5"]

relevant = {"doc2", "doc4", "doc6"}

print("Precision@3:", precision_at_k(retrieved, relevant, 3))

print("Recall@3:", recall_at_k(retrieved, relevant, 3))

print("MRR:", mean_reciprocal_rank(retrieved, relevant))
