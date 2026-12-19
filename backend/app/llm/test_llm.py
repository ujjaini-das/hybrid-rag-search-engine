
from app.llm.llm_client import generate_answer

prompt = "Explain what Retrieval Augmented Generation is in simple words."

answer = generate_answer(prompt)

print("\n========== LLM RESPONSE ==========")
print(answer)
