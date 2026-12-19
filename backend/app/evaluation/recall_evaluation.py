
import json

from app.storage.reranked_hybrid_search import reranked_hybrid_search


def recall_at_k(retrieved_sources, relevant_sources, k):
    retrieved_top_k = retrieved_sources[:k]

    relevant_found = set(retrieved_top_k).intersection(
        set(relevant_sources)
    )

    if not relevant_sources:
        return 0.0

    return len(relevant_found) / len(relevant_sources)


def evaluate_search():
    with open("data/evaluation_dataset.json", "r", encoding="utf-8") as file:
        dataset = json.load(file)

    recall_scores = {
        1: [],
        3: [],
        5: []
    }

    for item in dataset:
        query = item["query"]
        relevant_sources = item["relevant_sources"]

        results = reranked_hybrid_search(
            query,
            retrieve_limit=4,
            final_limit=4
        )

        retrieved_sources = [
            result["metadata"]["source"].replace("/", "\\")
            for result in results
        ]

        print("\n" + "=" * 60)
        print("QUERY:", query)
        print("RELEVANT SOURCES:", relevant_sources)
        print("RETRIEVED SOURCES:", retrieved_sources)

        for k in [1, 3, 5]:
            score = recall_at_k(
                retrieved_sources,
                relevant_sources,
                k
            )

            recall_scores[k].append(score)

            print(f"Recall@{k}: {score:.2f}")

    print("\n" + "=" * 60)
    print("FINAL EVALUATION RESULTS")

    for k, scores in recall_scores.items():
        average_recall = sum(scores) / len(scores) if scores else 0

        print(f"Average Recall@{k}: {average_recall:.4f}")

    print("=" * 60)


if __name__ == "__main__":
    evaluate_search()
