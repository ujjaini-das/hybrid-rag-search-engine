# Vector Databases and Semantic Search

Vector databases are specialized database systems designed to store and retrieve high-dimensional numerical vectors.

## Vector Embeddings

An embedding model converts text, images, or other data into numerical vectors. These vectors represent semantic features of the input.

## Similarity Search

Similarity search retrieves vectors that are closest to a query vector.

Cosine similarity, Euclidean distance, and dot product are common similarity measures.

## Qdrant

Qdrant is an open-source vector database that supports vector storage, similarity search, metadata filtering, and scalable retrieval.

## Collections and Payloads

A collection stores vectors with a defined dimensionality and distance metric.

Payloads store additional metadata alongside vectors, such as document text, source filenames, and categories.

## Semantic Search

Semantic search converts a user query into an embedding and compares it with stored document embeddings.

Unlike exact keyword matching, semantic search can retrieve conceptually related content even when the wording differs.

## Hybrid Search

Hybrid search combines vector-based semantic retrieval with traditional keyword retrieval to improve search coverage.

## Applications

Vector databases are used in RAG systems, recommendation engines, image retrieval, document search, and AI-powered knowledge assistants.
