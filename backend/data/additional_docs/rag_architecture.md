# Retrieval Augmented Generation Architecture

Retrieval Augmented Generation (RAG) is an architecture that combines information retrieval with large language models to generate context-aware answers.

## Document Ingestion

The ingestion pipeline loads documents from sources such as PDF, HTML, Markdown, and text files. Documents are cleaned and divided into smaller chunks.

## Text Embeddings

An embedding model converts text into numerical vectors. Semantically similar text is represented by vectors that are close in the embedding space.

## Vector Databases

Vector databases such as Qdrant store embeddings and their metadata. They support similarity searches to retrieve relevant document chunks.

## Keyword Search

BM25 is a ranking algorithm that retrieves documents using keyword matching. It considers term frequency, inverse document frequency, and document length.

## Hybrid Retrieval

Hybrid search combines semantic search and keyword search. Reciprocal Rank Fusion (RRF) merges their ranked results into a unified ranking.

## Reranking

A cross-encoder evaluates query-document pairs and reranks retrieved candidates according to their relevance.

## Answer Generation

The retrieved document chunks are passed to a large language model as context. The model generates an answer grounded in the retrieved information.

## Evaluation

RAG systems can be evaluated using Recall@K, Precision@K, Mean Reciprocal Rank, nDCG, faithfulness, and answer relevancy.

## Applications

RAG is useful for knowledge assistants, enterprise search, technical documentation search, customer support, and question-answering systems.
