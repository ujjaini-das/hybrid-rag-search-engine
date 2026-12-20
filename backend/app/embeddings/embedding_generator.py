import os
import numpy as np
from google import genai
from google.genai import types

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_embeddings(texts, task_type="RETRIEVAL_QUERY"):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768
        )
    )

    return np.array(
        [embedding.values for embedding in response.embeddings],
        dtype=np.float32
    )