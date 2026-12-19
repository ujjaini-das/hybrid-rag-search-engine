
def context_precision(retrieved_contexts, relevant_contexts):

    if not retrieved_contexts:
        return 0.0

    relevant_set = set(relevant_contexts)

    relevant_found = 0
    precision_sum = 0.0

    for rank, context in enumerate(retrieved_contexts, start=1):

        if context in relevant_set:
            relevant_found += 1
            precision_sum += relevant_found / rank

    if relevant_found == 0:
        return 0.0

    return precision_sum / relevant_found


def context_recall(retrieved_contexts, relevant_contexts):

    if not relevant_contexts:
        return 0.0

    retrieved_set = set(retrieved_contexts)

    relevant_found = len(
        retrieved_set.intersection(set(relevant_contexts))
    )

    return relevant_found / len(relevant_contexts)


if __name__ == "__main__":

    retrieved_contexts = [
        "FastAPI is a modern Python web framework.",
        "Machine learning allows computers to learn from data.",
        "FastAPI supports asynchronous programming."
    ]

    relevant_contexts = [
        "FastAPI is a modern Python web framework.",
        "FastAPI supports asynchronous programming."
    ]

    precision = context_precision(
        retrieved_contexts,
        relevant_contexts
    )

    recall = context_recall(
        retrieved_contexts,
        relevant_contexts
    )

    print("Context Precision:", round(precision, 4))
    print("Context Recall:", round(recall, 4))
