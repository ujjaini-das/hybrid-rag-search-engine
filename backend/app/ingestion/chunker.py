from app.ingestion.text_cleaner import clean_text

def create_chunks(text, chunk_size=500, overlap=100):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    text = clean_text(text)

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

def process_documents(documents):

    all_chunks = []

    for document in documents:

        chunks = create_chunks(document["content"])

        for index, chunk in enumerate(chunks):

            chunk_data = {
                "text": chunk,
                "metadata": {
                    "filename": document["filename"],
                    "file_type": document["file_type"],
                    "source": document["source"],
                    "chunk_index": index,
                    "character_count": len(chunk)
                }
            }

            all_chunks.append(chunk_data)

    return all_chunks