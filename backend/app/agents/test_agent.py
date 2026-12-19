
from app.agents.agent import run_agent

query = input("Enter your question: ")

result = run_agent(query)

print("\n========== AGENT RESPONSE ==========")

print("Selected Route:", result["route"])

print("\nAnswer:")
print(result["answer"])

print("\nSources:")

for source in result["sources"]:
    print(source)
