
import json
import os
import time
import numpy as np
from datetime import datetime

from app.storage.semantic_search import semantic_search
from app.storage.bm25_search import build_bm25_index, bm25_search
from app.storage.hybrid_search import hybrid_search
from app.storage.reranker import rerank_results

from app.ingestion.batch_loader import load_all_documents

from app.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
    ndcg_at_k
)


K_VALUES = [1, 3, 5, 10]
RETRIEVAL_LIMIT = 10


def normalize_source(source):
    return os.path.normcase(
        os.path.normpath(source)
    )


def get_source_names(results):

    retrieved_sources = []
    seen_sources = set()

    for result in results:

        if hasattr(result, "payload"):
            metadata = result.payload["metadata"]
        else:
            metadata = result["metadata"]

        source = normalize_source(
            metadata["source"]
        )

        if source not in seen_sources:
            seen_sources.add(source)
            retrieved_sources.append(source)

    return retrieved_sources


def normalize_relevant_sources(sources):

    return list(
        dict.fromkeys(
            normalize_source(source)
            for source in sources
        )
    )


def retrieve_semantic(query):
    return semantic_search(
        query,
        limit=RETRIEVAL_LIMIT
    )


def retrieve_bm25(query):

    bm25, chunks = build_bm25_index()

    return bm25_search(
        query,
        bm25,
        chunks,
        limit=RETRIEVAL_LIMIT
    )


def retrieve_hybrid(query):
    return hybrid_search(
        query,
        limit=RETRIEVAL_LIMIT
    )


def retrieve_reranked(query):

    results = retrieve_hybrid(query)

    return rerank_results(
        query,
        results,
        limit=RETRIEVAL_LIMIT
    )


def calculate_metrics(retrieved, relevant):

    scores = {
        "Precision": {},
        "Recall": {},
        "nDCG": {},
        "MRR": mean_reciprocal_rank(
            retrieved,
            relevant
        )
    }

    for k in K_VALUES:

        scores["Precision"][str(k)] = precision_at_k(
            retrieved,
            relevant,
            k
        )

        scores["Recall"][str(k)] = recall_at_k(
            retrieved,
            relevant,
            k
        )

        scores["nDCG"][str(k)] = ndcg_at_k(
            retrieved,
            relevant,
            k
        )

    return scores


def evaluate_method(name, dataset, retrieval_function):

    metric_results = []
    latencies = []

    print("\n" + "=" * 65)
    print("EVALUATING:", name)
    print("=" * 65)

    for index, item in enumerate(dataset):

        query = item["query"]

        relevant_sources = normalize_relevant_sources(
            item["relevant_sources"]
        )

        start_time = time.perf_counter()

        results = retrieval_function(query)

        elapsed = time.perf_counter() - start_time

        latencies.append(elapsed)

        retrieved_sources = get_source_names(results)

        metrics = calculate_metrics(
            retrieved_sources,
            relevant_sources
        )

        metric_results.append(metrics)

        print(
            f"\nQuery {index + 1}/{len(dataset)}: {query}"
        )

        print(
            f"Retrieved sources: {len(retrieved_sources)}"
        )

        print(
            f"Latency: {elapsed:.4f} seconds"
        )

        print(
            f"Precision@1: {metrics['Precision']['1']:.4f}"
        )

        print(
            f"Recall@3: {metrics['Recall']['3']:.4f}"
        )

        print(
            f"MRR: {metrics['MRR']:.4f}"
        )

    average_scores = {
        "Precision": {},
        "Recall": {},
        "nDCG": {},
        "MRR": 0.0
    }

    for metric in ["Precision", "Recall", "nDCG"]:

        for k in K_VALUES:

            values = [
                result[metric][str(k)]
                for result in metric_results
            ]

            average_scores[metric][str(k)] = (
                float(np.mean(values))
                if values else 0.0
            )

    mrr_values = [
        result["MRR"]
        for result in metric_results
    ]

    average_scores["MRR"] = (
        float(np.mean(mrr_values))
        if mrr_values else 0.0
    )

    latency_results = {
        "average_seconds": float(np.mean(latencies)),
        "p95_seconds": float(np.percentile(latencies, 95)),
        "minimum_seconds": float(np.min(latencies)),
        "maximum_seconds": float(np.max(latencies))
    }

    print("\nAVERAGE RESULTS:", name)

    print(
        "Precision@1:",
        round(average_scores["Precision"]["1"], 4)
    )

    print(
        "Recall@3:",
        round(average_scores["Recall"]["3"], 4)
    )

    print(
        "MRR:",
        round(average_scores["MRR"], 4)
    )

    print(
        "Average latency:",
        round(latency_results["average_seconds"], 4),
        "seconds"
    )

    print(
        "P95 latency:",
        round(latency_results["p95_seconds"], 4),
        "seconds"
    )

    return {
        "metrics": average_scores,
        "latency": latency_results
    }


def evaluate_search():

    with open(
        "data/evaluation_dataset.json",
        "r",
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    documents = load_all_documents("data")

    corpus_size = len(documents)

    print("\n" + "=" * 65)
    print("RETRIEVAL EVALUATION")
    print("=" * 65)

    print("Total queries:", len(dataset))
    print("Corpus documents:", corpus_size)
    print("K values:", K_VALUES)

    # Build the BM25 index before measuring queries.
    # This excludes one-time index construction from BM25 latency.
    build_bm25_index()

    methods = {
        "semantic_search": retrieve_semantic,
        "bm25_search": retrieve_bm25,
        "hybrid_search": retrieve_hybrid,
        "hybrid_search_with_reranking": retrieve_reranked
    }

    results = {}

    for name, retrieval_function in methods.items():

        results[name] = evaluate_method(
            name,
            dataset,
            retrieval_function
        )

    report = {
        "evaluation_date": datetime.now().isoformat(),
        "number_of_queries": len(dataset),
        "corpus_size": corpus_size,
        "k_values": K_VALUES,
        "retrieval_limit": RETRIEVAL_LIMIT,
        "evaluation_level": "source-level",
        "latency_unit": "seconds",
        "latency_note": (
            "Includes retrieval and embedding API time. "
            "BM25 index construction is excluded. "
            "CrossEncoder loading may be included in its first query."
        ),
        "results": results
    }

    os.makedirs(
        "evaluation_reports",
        exist_ok=True
    )

    report_path = os.path.join(
        "evaluation_reports",
        "retrieval_comparison.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\n" + "=" * 65)
    print("EVALUATION COMPLETED")
    print("=" * 65)

    print("Report saved to:", report_path)


if __name__ == "__main__":
    evaluate_search()
