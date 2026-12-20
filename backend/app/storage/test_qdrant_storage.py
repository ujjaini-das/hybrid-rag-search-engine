from app.ingestion.batch_loader import load_all_documents
from app.ingestion.chunker import process_documents
from app.embeddings.embedding_generator import generate_embeddings

from app.storage.qdrant_storage import (
    create_collection,
    store_chunks,
    get_collection_count
)

documents = load_all_documents("data")

chunks = process_documents(documents)

texts = [chunk["text"] for chunk in chunks]

embeddings = generate_embeddings(
    texts,
    task_type="RETRIEVAL_DOCUMENT"
)

create_collection()

store_chunks(chunks, embeddings)

count = get_collection_count()

print("\nTotal documents:", len(documents))
print("Total chunks:", len(chunks))
print("Total vectors stored:", count)
