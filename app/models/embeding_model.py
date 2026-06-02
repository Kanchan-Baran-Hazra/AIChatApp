import asyncio
from typing import Optional
from langchain_ollama import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from ..core.config import Config
# Alternatively, if you are using specific cloud providers:
# from langchain_openai import OpenAIEmbeddings

class EmbeddingModels:
    def __init__(
        self,
        local_embed_model: str = "nomic-embed-text:v1.5",
        cloud_embed_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        base_url: str = "http://localhost:11434"
    ):
        """
        An async-ready client wrapper for LangChain Embedding models.
        """
        self.local_embed_model = local_embed_model
        self.cloud_embed_model = cloud_embed_model
        self.base_url = base_url

        self._local_embeddings: Optional[OllamaEmbeddings] = None
        self._cloud_embeddings: Optional[HuggingFaceEmbeddings] = None

        # Lock to ensure thread/task safety during async initialization
        self._model_lock = asyncio.Lock()

    async def get_local_embeddings(self) -> OllamaEmbeddings:
        """Asynchronously returns the thread-safe local Ollama Embeddings instance."""
        if self._local_embeddings is None:
            async with self._model_lock:
                if self._local_embeddings is None:  # Double-check pattern
                    self._local_embeddings = OllamaEmbeddings(
                        model=self.local_embed_model,
                        base_url=self.base_url
                    )
        return self._local_embeddings

    async def get_cloud_embeddings(self) -> HuggingFaceEmbeddings:
        """Asynchronously returns the thread-safe HuggingFace Embeddings instance."""
        if self._cloud_embeddings is None:
            async with self._model_lock:
                if self._cloud_embeddings is None:  # Double-check pattern
                    model_kwargs = {"token": Config.HUGGINGFACE_API_KEY} if Config.HUGGINGFACE_API_KEY else {}
                    
                    self._cloud_embeddings = HuggingFaceEmbeddings(
                        model_name=self.cloud_embed_model,
                        model_kwargs=model_kwargs,
                        encode_kwargs={}
                    )
        return self._cloud_embeddings