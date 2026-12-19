
import asyncio

from app.evaluation.ragas_config import answer_relevancy_metric


async def evaluate_answer(question, answer):

    result = await answer_relevancy_metric.ascore(
        user_input=question,
        response=answer
    )

    return result.value


async def main():

    question = "What is FastAPI?"

    relevant_answer = (
        "FastAPI is a modern Python web framework "
        "that supports asynchronous programming."
    )

    irrelevant_answer = (
        "Machine learning allows computers to learn from data."
    )

    print("\nQUESTION:", question)

    print("\nEvaluating relevant answer...")

    relevant_score = await evaluate_answer(
        question,
        relevant_answer
    )

    print("Relevant Answer Score:", round(relevant_score, 4))

    print("\nEvaluating irrelevant answer...")

    irrelevant_score = await evaluate_answer(
        question,
        irrelevant_answer
    )

    print("Irrelevant Answer Score:", round(irrelevant_score, 4))

    if relevant_score > irrelevant_score:
        print("\nSUCCESS: Relevant answer scored higher!")
    else:
        print("\nReview the evaluation results.")


if __name__ == "__main__":
    asyncio.run(main())
