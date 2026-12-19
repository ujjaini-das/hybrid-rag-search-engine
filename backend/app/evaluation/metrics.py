
def precision_at_k(retrieved, relevant, k):
    if k == 0:
        return 0

    top_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in top_k if doc in relevant
    )

    return relevant_count / k


def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0

    top_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in top_k if doc in relevant
    )

    return relevant_count / len(relevant)


def mean_reciprocal_rank(retrieved, relevant):
    for index, doc in enumerate(retrieved):
        if doc in relevant:
            return 1 / (index + 1)

    return 0
