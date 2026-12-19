
from app.storage.reranked_hybrid_search import reranked_hybrid_search
from app.llm.llm_client import generate_answer_stream


def stream_rag_answer(query):

    documents = reranked_hybrid_search(
        query,
        retrieve_limit=10,
        final_limit=5
    )

    if not documents:
        yield "No relevant documents were found."
        return

    context = "\n\n".join(
        document["text"]
        for document in documents
    )

    prompt = f"""
You are a helpful technical assistant.

Answer using only the context below.
If the answer is not available, say so.

Context:
{context}

Question:
{query}

Answer:
"""

    for token in generate_answer_stream(prompt):
        yield token
