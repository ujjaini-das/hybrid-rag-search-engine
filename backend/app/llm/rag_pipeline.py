
from app.storage.reranked_hybrid_search import reranked_hybrid_search
from app.llm.llm_client import generate_answer


def answer_question(query):

    retrieved_documents = reranked_hybrid_search(
        query,
        retrieve_limit=10,
        final_limit=5
    )

    if not retrieved_documents:
        return {
            "question": query,
            "answer": "No relevant documents were found.",
            "sources": []
        }

    context_parts = []

    for index, document in enumerate(retrieved_documents):

        source_name = document["metadata"]["source"]

        context_parts.append(
            f"[Source {index + 1}: {source_name}]\n"
            f"{document['text']}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are a reliable technical assistant.

Answer the question using ONLY the provided context.

Rules:
1. Do not invent facts.
2. If the context does not contain the answer, say so.
3. Include source citations like [Source 1] in your answer.
4. Only cite sources that actually support your statements.
5. Keep the answer clear and simple.

Context:
{context}

Question:
{query}

Answer:
"""

    answer = generate_answer(prompt)

    return {
        "question": query,
        "answer": answer,
        "sources": [
            {
                "source_id": index + 1,
                "filename": document["metadata"]["source"],
                "chunk_index": document["metadata"]["chunk_index"]
            }
            for index, document in enumerate(retrieved_documents)
        ]
    }
