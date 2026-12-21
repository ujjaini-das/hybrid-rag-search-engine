
import os
from unittest.mock import patch

os.environ.setdefault("GEMINI_API_KEY", "test-key-for-ci")

from app.cache.cached_rag import cached_answer_question


def test_cache_hit_returns_cached_result():

    expected_result = {
        "answer": "FastAPI is a Python framework.",
        "sources": []
    }

    with patch(
        "app.cache.cached_rag.check_redis_connection",
        return_value=True
    ), patch(
        "app.cache.cached_rag.get_semantic_cache",
        return_value=expected_result
    ), patch(
        "app.cache.cached_rag.answer_question"
    ) as mock_answer, patch(
        "app.cache.cached_rag.save_semantic_cache"
    ) as mock_save:

        result = cached_answer_question("What is FastAPI?")

    assert result == expected_result
    mock_answer.assert_not_called()
    mock_save.assert_not_called()


def test_redis_unavailable_runs_rag_directly():

    expected_result = {
        "answer": "FastAPI is a Python framework.",
        "sources": []
    }

    with patch(
        "app.cache.cached_rag.check_redis_connection",
        return_value=False
    ), patch(
        "app.cache.cached_rag.answer_question",
        return_value=expected_result
    ) as mock_answer, patch(
        "app.cache.cached_rag.get_semantic_cache"
    ) as mock_cache, patch(
        "app.cache.cached_rag.save_semantic_cache"
    ) as mock_save:

        result = cached_answer_question("What is FastAPI?")

    assert result == expected_result
    mock_answer.assert_called_once_with("What is FastAPI?")
    mock_cache.assert_not_called()
    mock_save.assert_not_called()


def test_cache_read_failure_runs_rag_pipeline():

    expected_result = {
        "answer": "FastAPI is a Python framework.",
        "sources": []
    }

    with patch(
        "app.cache.cached_rag.check_redis_connection",
        return_value=True
    ), patch(
        "app.cache.cached_rag.get_semantic_cache",
        side_effect=Exception("Redis unavailable")
    ), patch(
        "app.cache.cached_rag.answer_question",
        return_value=expected_result
    ) as mock_answer, patch(
        "app.cache.cached_rag.save_semantic_cache"
    ) as mock_save:

        result = cached_answer_question("What is FastAPI?")

    assert result == expected_result
    mock_answer.assert_called_once_with("What is FastAPI?")
    mock_save.assert_called_once_with(
        "What is FastAPI?",
        expected_result
    )


def test_cache_write_failure_still_returns_result():

    expected_result = {
        "answer": "FastAPI is a Python framework.",
        "sources": []
    }

    with patch(
        "app.cache.cached_rag.check_redis_connection",
        return_value=True
    ), patch(
        "app.cache.cached_rag.get_semantic_cache",
        return_value=None
    ), patch(
        "app.cache.cached_rag.answer_question",
        return_value=expected_result
    ), patch(
        "app.cache.cached_rag.save_semantic_cache",
        side_effect=Exception("Redis unavailable")
    ):

        result = cached_answer_question("What is FastAPI?")

    assert result == expected_result
