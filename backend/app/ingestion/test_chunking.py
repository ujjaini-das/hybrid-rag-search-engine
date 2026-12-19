from app.ingestion.batch_loader import load_all_documents
from app.ingestion.chunker import process_documents

documents = load_all_documents("data")

chunks = process_documents(documents)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n--------------------------")
    print("Metadata:", chunk["metadata"])
    print("Text:", chunk["text"])