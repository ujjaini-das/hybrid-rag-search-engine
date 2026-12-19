
import time
from app.llm.rag_pipeline import answer_question


def evaluate_latency():
    question = "What is FastAPI and how does it work?"

    print("\nQuestion:", question)
    print("\nRunning complete RAG pipeline...")

    start_time = time.perf_counter()

    result = answer_question(question)

    end_time = time.perf_counter()

    latency = end_time - start_time

    print("\nGenerated Answer:")
    print(result["answer"])

    print("\nTotal Sources:", len(result["sources"]))
    print("End-to-End Latency:", round(latency, 2), "seconds")


if __name__ == "__main__":
    evaluate_latency()
