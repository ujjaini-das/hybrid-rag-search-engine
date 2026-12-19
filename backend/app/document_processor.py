
import json

documents = [
    {
        "id": 1,
        "title": "Python",
        "content": "Python is a programming language."
    },
    {
        "id": 2,
        "title": "FastAPI",
        "content": "FastAPI is a Python web framework."
    },
    {
        "id": 3,
        "title": "React",
        "content": "React is a JavaScript library."
    }
]

def clean_text(text):
    return text.strip().lower()

def process_documents(documents):
    processed_documents = []

    for document in documents:
        processed = {
            "id": document["id"],
            "title": document["title"],
            "content": clean_text(document["content"])
        }

        processed_documents.append(processed)

    return processed_documents

result = process_documents(documents)

print(json.dumps(result, indent=4))
