from abc import ABC, abstractmethod
from typing import AsyncGenerator, Any

class BaseLLMClient(ABC):
    """Abstract interface for LLM client providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = False,
        **kwargs: Any
    ) -> str:
        """Generate a complete text completion."""
        pass

    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, str]],
        json_mode: bool = False,
        **kwargs: Any
    ) -> str:
        """Execute a multi-turn chat completion."""
        pass

    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        """Stream token chunks from chat completion."""
        pass
