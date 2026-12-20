
import pytest

from app.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
    ndcg_at_k
)


def test_precision_at_k():
    retrieved = ["doc1", "doc2", "doc3"]
    relevant = {"doc1", "doc3"}

    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(2 / 3)


def test_recall_at_k():
    retrieved = ["doc1", "doc2", "doc3"]
    relevant = {"doc1", "doc3"}

    assert recall_at_k(retrieved, relevant, 3) == 1.0


def test_mean_reciprocal_rank():
    retrieved = ["doc1", "doc2", "doc3"]
    relevant = {"doc2", "doc3"}

    assert mean_reciprocal_rank(retrieved, relevant) == 0.5


def test_ndcg_at_k():
    retrieved = ["doc2", "doc1", "doc3"]
    relevant = {"doc1", "doc3"}

    expected = (
        (1 / 2) + (1 / 1.5849625007)
    ) / (
        1 + (1 / 1.5849625007)
    )

    assert ndcg_at_k(retrieved, relevant, 3) == pytest.approx(expected)


def test_precision_with_zero_k():
    assert precision_at_k(["doc1"], {"doc1"}, 0) == 0.0


def test_recall_with_empty_relevant_documents():
    assert recall_at_k(["doc1"], set(), 3) == 0.0


def test_mrr_when_no_relevant_document_is_found():
    assert mean_reciprocal_rank(["doc1", "doc2"], {"doc3"}) == 0.0


def test_ndcg_with_zero_k():
    assert ndcg_at_k(["doc1"], {"doc1"}, 0) == 0.0


def test_ndcg_with_empty_relevant_documents():
    assert ndcg_at_k(["doc1"], set(), 3) == 0.0
