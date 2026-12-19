
def route_query(query):

    query = query.lower().strip()

    general_keywords = [
        "hello",
        "hi",
        "hey",
        "good morning",
        "good evening",
        "who are you",
        "what can you do"
    ]

    for keyword in general_keywords:

        if query == keyword or query.startswith(keyword + " "):
            return "general"

    return "retrieval"
