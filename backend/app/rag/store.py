from __future__ import annotations
import os
from pathlib import Path
import chromadb
from chromadb.config import Settings as ChromaSettings
from backend.app.core.config import settings
from backend.app.rag.embeddings import SentenceTransformerEmbeddingFunction

COLLECTION_NAME = "cjn_knowledge"

def get_chroma_client() -> chromadb.PersistentClient:
    """Returns a persistent Chroma DB client."""
    persist_dir = settings.chroma_persist_path
    os.makedirs(persist_dir, exist_ok=True)
    return chromadb.PersistentClient(
        path=persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False, is_persistent=True)
    )

def get_or_create_collection(client: chromadb.PersistentClient | None = None) -> chromadb.Collection:
    """
    Returns or creates the knowledge collection.
    Configured with cosine distance metric for accurate semantic similarity.
    """
    if client is None:
        client = get_chroma_client()
    
    embedding_fn = SentenceTransformerEmbeddingFunction(settings.EMBEDDING_MODEL)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )
