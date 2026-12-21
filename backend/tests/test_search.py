
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app

client = TestClient(app)


def test_search_success():
    expected_result = {
        "answer": "FastAPI is a Python web framework.",
        "sources": []
    }

    with patch(
        "app.routes.search.cached_answer_question",
        return_value=expected_result
    ) as mock_answer:
        response = client.post(
            "/api/search",
            json={"query": "What is FastAPI?"}
        )

    assert response.status_code == 200
    assert response.json() == expected_result
    mock_answer.assert_called_once_with("What is FastAPI?")


def test_search_empty_query():
    response = client.post(
        "/api/search",
        json={"query": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Query cannot be empty"


def test_search_pipeline_error():
    with patch(
        "app.routes.search.cached_answer_question",
        side_effect=Exception("Test error")
    ):
        response = client.post(
            "/api/search",
            json={"query": "What is FastAPI?"}
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Test error"


def test_stream_search_success():
    def fake_stream(query):
        yield "FastAPI "
        yield "is a Python framework."

    with patch(
        "app.routes.stream.stream_rag_answer",
        side_effect=fake_stream
    ) as mock_stream:
        response = client.post(
            "/api/search/stream",
            json={"query": "What is FastAPI?"}
        )

    assert response.status_code == 200
    assert response.text == "FastAPI is a Python framework."
    mock_stream.assert_called_once_with("What is FastAPI?")


def test_stream_search_empty_query():
    response = client.post(
        "/api/search/stream",
        json={"query": "   "}
    )

    assert response.status_code == 200
    assert response.json() == {
        "error": "Query cannot be empty"
    }
