
import asyncio

from app.evaluation.ragas_config import faithfulness_metric


async def test_faithfulness():

    question = "What is FastAPI?"

    context = [
        "FastAPI is a modern Python web framework. It supports asynchronous programming."
    ]

    answer = (
        "FastAPI is a database management system "
        "created by Microsoft. It is used for storing images."
    )

    print("\nQUESTION:", question)
    print("\nCONTEXT:", context)
    print("\nANSWER:", answer)

    print("\nRunning Faithfulness Evaluation...")

    result = await faithfulness_metric.ascore(
        user_input=question,
        response=answer,
        retrieved_contexts=context
    )

    print("\nFAITHFULNESS SCORE:", result.value)

    if result.value < 0.5:
        print("SUCCESS: Unsupported claims were detected!")
    else:
        print("Review: The evaluator did not strongly penalize this answer.")


if __name__ == "__main__":
    asyncio.run(test_faithfulness())
