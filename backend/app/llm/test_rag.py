
from app.llm.rag_pipeline import answer_question

query = input("Ask a technical question: ")

result = answer_question(query)

print("\n========== RAG ANSWER ==========")

print("\nQuestion:", result["question"])

print("\nAnswer:")
print(result["answer"])

print("\n========== SOURCES ==========")

for source in result["sources"]:
    print(
        f"[Source {source['source_id']}]",
        source["filename"],
        "| Chunk:", source["chunk_index"]
    )
