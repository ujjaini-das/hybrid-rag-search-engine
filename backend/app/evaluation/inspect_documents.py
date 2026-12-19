
from app.ingestion.batch_loader import load_all_documents
from app.ingestion.chunker import process_documents

documents = load_all_documents("data")
chunks = process_documents(documents)

print("\nTOTAL DOCUMENTS:", len(documents))
print("TOTAL CHUNKS:", len(chunks))

for index, chunk in enumerate(chunks):
    print("\n" + "=" * 60)
    print("CHUNK:", index)
    print("SOURCE:", chunk["metadata"]["source"])
    print("CHUNK INDEX:", chunk["metadata"]["chunk_index"])
    print("CONTENT:")
    print(chunk["text"])
    print("=" * 60)
