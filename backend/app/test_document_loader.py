
from app.ingestion.document_loader import load_document

files = [
    "data/sample.txt",
    "data/sample.md",
    "data/sample.html",
    "data/sample.pdf"
]

for file_path in files:
    document = load_document(file_path)

    print("\n----------------------------")
    print("Filename:", document["filename"])
    print("File Type:", document["file_type"])
    print("Content:")
    print(document["content"])
