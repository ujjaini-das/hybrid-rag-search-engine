
from app.storage.reranked_hybrid_search import reranked_hybrid_search
from app.llm.llm_client import generate_answer


def clean_answer(text):
    if "\u00e2" in text or "\u00c3" in text:
        try:
            return text.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return text

    return text


def answer_question(query):

    retrieved_documents = reranked_hybrid_search(
        query,
        retrieve_limit=10,
        final_limit=10
    )

    unique_documents = []
    seen_chunks = set()

    for document in retrieved_documents:
        metadata = document["metadata"]

        source = metadata["source"].replace("\\", "/")
        chunk_index = metadata["chunk_index"]

        unique_key = (source.lower(), chunk_index)

        if unique_key not in seen_chunks:
            seen_chunks.add(unique_key)
            unique_documents.append(document)

    retrieved_documents = unique_documents[:5]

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
3. Cite sources using plain text only, exactly like [Source 1].
4. Avoid special citation tokens and unusual symbols.
5. Only cite sources that actually support your statements.
6. Keep the answer clear and simple.
7. Use normal English text.

Context:
{context}

Question:
{query}

Answer:
"""

    answer = clean_answer(generate_answer(prompt))

    return {
        "question": query,
        "answer": answer,
        "sources": [
            {
                "source_id": index + 1,
                "filename": document["metadata"]["source"].replace("\\", "/"),
                "chunk_index": document["metadata"]["chunk_index"]
            }
            for index, document in enumerate(retrieved_documents)
        ]
    }
