
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Hybrid RAG Search Engine is running!"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_evaluation_endpoint():
    response = client.get("/api/evaluation")

    assert response.status_code == 200


def test_evaluation_response_structure():
    response = client.get("/api/evaluation")

    data = response.json()

    assert "evaluation_date" in data
    assert data["number_of_queries"] == 60
    assert data["corpus_size"] == 14

    assert "results" in data

    expected_methods = {
        "semantic_search",
        "bm25_search",
        "hybrid_search",
        "hybrid_search_with_reranking"
    }

    assert set(data["results"].keys()) == expected_methods


def test_empty_search_query():
    response = client.post(
        "/api/search",
        json={"query": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Query cannot be empty"
