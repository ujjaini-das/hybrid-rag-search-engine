
def precision_at_k(retrieved, relevant, k):
    if k <= 0:
        return 0.0

    top_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in top_k if doc in relevant
    )

    return relevant_count / k


def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0

    top_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in top_k if doc in relevant
    )

    return relevant_count / len(relevant)


def mean_reciprocal_rank(retrieved, relevant):
    for index, doc in enumerate(retrieved):
        if doc in relevant:
            return 1 / (index + 1)

    return 0.0


def ndcg_at_k(retrieved, relevant, k):
    if k <= 0 or not relevant:
        return 0.0

    import math

    top_k = retrieved[:k]

    dcg = sum(
        1 / math.log2(index + 2)
        for index, doc in enumerate(top_k)
        if doc in relevant
    )

    ideal_relevant_count = min(len(relevant), k)

    ideal_dcg = sum(
        1 / math.log2(index + 2)
        for index in range(ideal_relevant_count)
    )

    return dcg / ideal_dcg if ideal_dcg else 0.0
