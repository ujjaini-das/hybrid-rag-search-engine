import json

document = {
    "id": 1,
    "title": "RAG Introduction",
    "content": "RAG combines retrieval and generation.",
    "source": "Technical Documentation"
}

json_data = json.dumps(document, indent=4)

print(json_data)