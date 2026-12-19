
import json
from app.document_processor import clean_text, process_documents

def test_clean_text():
    result = clean_text("  HELLO RAG  ")
    assert result == "hello rag"

def test_process_documents():
    documents = [
        {
            "id": 1,
            "title": "Python",
            "content": "  Python is easy.  "
        },
        {
            "id": 2,
            "title": "FastAPI",
            "content": "FASTAPI IS FAST."
        }
    ]

    result = process_documents(documents)

    assert len(result) == 2
    assert result[0]["content"] == "python is easy."
    assert result[1]["content"] == "fastapi is fast."

def test_json():
    document = {
        "title": "RAG",
        "category": "AI"
    }

    converted = json.dumps(document)
    restored = json.loads(converted)

    assert restored == document

def test_file():
    with open("data/sample.txt", "r", encoding="utf-8") as file:
        content = file.read()

    assert len(content) > 0
    assert "Python" in content

test_clean_text()
test_process_documents()
test_json()
test_file()

print("ALL DAY 2 TESTS PASSED!")
