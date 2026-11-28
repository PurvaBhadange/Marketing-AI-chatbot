import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

from sentence_transformers import SentenceTransformer
from typing import Sequence
import chromadb
from chromadb.api.types import EmbeddingFunction, Documents, Embeddings
from backend.app.core.config import settings

_model = None

def get_sentence_transformer() -> SentenceTransformer:
    global _model
    if _model is None:
        try:
            # Try offline local cache first to avoid network latency/DNS blocks
            _model = SentenceTransformer(settings.EMBEDDING_MODEL, local_files_only=True)
        except Exception:
            _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model

class SentenceTransformerEmbeddingFunction(EmbeddingFunction):
    """Chroma-compatible embedding function using SentenceTransformers."""
    
    def __init__(self, model_name: str | None = None):
        if model_name is None or model_name == settings.EMBEDDING_MODEL:
            self.model = get_sentence_transformer()
        else:
            try:
                self.model = SentenceTransformer(model_name, local_files_only=True)
            except Exception:
                self.model = SentenceTransformer(model_name)

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = self.model.encode(list(input), convert_to_numpy=True, normalize_embeddings=True)
        return embeddings.tolist()

class EmbeddingService:
    """Wrapper providing direct text and query embedding helpers."""
    def __init__(self):
        self.model = get_sentence_transformer()

    def embed_texts(self, texts: list[str]):
        return self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    def embed_query(self, query: str):
        return self.model.encode(query, convert_to_numpy=True, normalize_embeddings=True)

embedding_service = EmbeddingService()
