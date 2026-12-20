
from pathlib import Path
from app.ingestion.document_loader import load_document


def load_all_documents(folder_path):
    folder = Path(folder_path)

    supported_formats = [".txt", ".md", ".pdf", ".html"]

    documents = []

    for file_path in folder.rglob("*"):

        if file_path.is_file() and file_path.suffix.lower() in supported_formats:
            try:
                document = load_document(file_path)
                documents.append(document)

            except Exception as error:
                print(f"Failed to load {file_path.name}: {error}")

    return documents


if __name__ == "__main__":
    documents = load_all_documents("data")

    print("Total documents loaded:", len(documents))

    for document in documents:
        print("\nFilename:", document["filename"])
        print("Characters:", len(document["content"]))
