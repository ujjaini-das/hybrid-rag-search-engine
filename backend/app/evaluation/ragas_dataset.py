
from datasets import Dataset

questions = [
    "What is FastAPI?",
    "What does RAG stand for?",
    "What is machine learning?",
    "What is Python?"
]

contexts = [
    [
        "FastAPI is a modern Python web framework. It supports asynchronous programming.",
        "Python is a programming language. FastAPI is a modern Python framework used for building APIs."
    ],
    [
        "RAG stands for Retrieval Augmented Generation. It retrieves relevant documents, passes them to an LLM, and generates an answer using retrieved context.",
        "Retrieval Augmented Generation combines information retrieval with language models."
    ],
    [
        "Machine learning allows computers to learn from data. Deep learning is a subset of machine learning."
    ],
    [
        "Python is a programming language. FastAPI is a modern Python framework used for building APIs."
    ]
]

answers = [
    "FastAPI is a modern Python web framework that supports asynchronous programming.",
    "RAG stands for Retrieval Augmented Generation. It retrieves relevant documents and uses an LLM to generate an answer.",
    "Machine learning allows computers to learn from data. Deep learning is a subset of machine learning.",
    "Python is a programming language."
]

ground_truths = [
    "FastAPI is a modern Python web framework that supports asynchronous programming.",
    "RAG stands for Retrieval Augmented Generation. It combines information retrieval with language models.",
    "Machine learning allows computers to learn from data. Deep learning is a subset of machine learning.",
    "Python is a programming language."
]

dataset = Dataset.from_dict({
    "question": questions,
    "contexts": contexts,
    "answer": answers,
    "ground_truth": ground_truths
})

print(dataset)
print("\nDataset created successfully!")
