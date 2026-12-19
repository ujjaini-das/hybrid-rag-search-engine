from app.ingestion.batch_loader import load_all_documents
from app.ingestion.chunker import process_documents
from app.embeddings.embedding_generator import generate_embeddings

documents = load_all_documents("data")

chunks = process_documents(documents)

texts = [chunk["text"] for chunk in chunks]

embeddings = generate_embeddings(texts)

print("\nTotal documents:", len(documents))
print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)

print("\nFirst chunk:")
print(texts[0])

print("\nFirst embedding:")
print(embeddings[0][:10])

print("\nEmbedding dimensions:", len(embeddings[0]))