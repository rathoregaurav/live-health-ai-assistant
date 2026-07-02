"""Medical RAG pipeline combining chunking, embedding, and retrieval (M6)."""

from typing import List, Dict, Any, Tuple
from app.rag.embedder import embedder
from app.rag.vector_store import vector_store
from app.observability.logger import logger
from app.observability.tracer import trace_method


class MedicalRAG:
    """RAG pipeline for medical document retrieval (M6)."""

    def __init__(self):
        self.embedder = embedder
        self.vector_store = vector_store

    @trace_method("rag_ingest")
    def ingest_documents(self, documents: List[Dict[str, Any]]):
        """Process and index medical documents."""
        chunks = []
        for doc in documents:
            doc_chunks = self._chunk_document(doc)
            chunks.extend(doc_chunks)

        if chunks:
            texts = [c["text"] for c in chunks]
            embeddings = self.embedder.embed(texts)
            self.vector_store.add_chunks(chunks, embeddings)
            logger.info("Ingested {n} chunks from {d} documents", n=len(chunks), d=len(documents))
        return len(chunks)

    def _chunk_document(self, doc: Dict[str, Any], chunk_size: int = 500, overlap: int = 50) -> List[Dict[str, Any]]:
        """Split a document into overlapping chunks (M6 - chunking)."""
        text = doc.get("text", "")
        title = doc.get("title", "Untitled")
        source = doc.get("source", "unknown")
        metadata = doc.get("metadata", {})

        words = text.split()
        chunks = []

        if len(words) <= chunk_size:
            chunks.append({
                "text": text,
                "title": title,
                "source": source,
                "metadata": metadata,
                "chunk_index": 0,
            })
            return chunks

        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            if len(chunk_text.strip()) < 20:
                continue
            chunks.append({
                "text": chunk_text,
                "title": title,
                "source": source,
                "metadata": metadata,
                "chunk_index": len(chunks),
            })

        return chunks

    @trace_method("rag_retrieve")
    def retrieve(self, query: str, k: int = 5) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Retrieve relevant medical context for a query."""
        query_embedding = self.embedder.embed_query(query)
        results = self.vector_store.search(query_embedding, k=k)

        chunks = []
        citations = []
        for chunk, score in results:
            chunks.append(chunk)
            citation = f"{chunk.get('title', 'Source')} (relevance: {score:.2f})"
            citations.append(citation)

        logger.info("Retrieved {n} chunks for query (top score: {score:.3f})",
                    n=len(chunks), score=results[0][1] if results else 0)
        return chunks, citations

    def format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks into a context string for the LLM."""
        if not chunks:
            return "No relevant medical information found."

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source = chunk.get("title", "Medical Reference")
            context_parts.append(f"[Source {i}: {source}]\n{chunk['text']}\n")

        return "\n---\n".join(context_parts)


# Singleton
medical_rag = MedicalRAG()