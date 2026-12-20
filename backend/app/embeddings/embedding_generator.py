
from sentence_transformers import SentenceTransformer

model = None

def generate_embeddings(texts):
    global model

    if model is None:
        print("Loading embedding model...")
        model = SentenceTransformer(
            "all-MiniLM-L6-v2",
            device="cpu"
        )

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return embeddings
