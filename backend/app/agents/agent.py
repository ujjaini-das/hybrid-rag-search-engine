
from app.agents.query_router import route_query
from app.llm.rag_pipeline import answer_question
from app.llm.llm_client import generate_answer


def run_agent(query):

    route = route_query(query)

    if route == "general":

        answer = generate_answer(
            f"Respond briefly and helpfully to this message: {query}"
        )

        return {
            "route": "general",
            "answer": answer,
            "sources": []
        }

    result = answer_question(query)

    return {
        "route": "retrieval",
        "answer": result["answer"],
        "sources": result["sources"]
    }
