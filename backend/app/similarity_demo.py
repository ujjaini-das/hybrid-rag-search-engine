
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "I love programming.",
    "I enjoy coding.",
    "The weather is very cold today."
]

embeddings = model.encode(sentences, convert_to_tensor=True)

similarity_1 = util.cos_sim(
    embeddings[0],
    embeddings[1]
)

similarity_2 = util.cos_sim(
    embeddings[0],
    embeddings[2]
)

print("Programming vs Coding:", similarity_1.item())

print("Programming vs Weather:", similarity_2.item())
