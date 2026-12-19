
from app.cache.cached_rag import cached_answer_question

query = input("Ask a question: ")

answer = cached_answer_question(query)

print("\n========== ANSWER ==========")
print(answer)
