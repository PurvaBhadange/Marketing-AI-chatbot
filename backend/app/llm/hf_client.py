import json
import logging
from typing import Any, AsyncGenerator

import httpx

from backend.app.core.config import settings
from backend.app.llm.base import BaseLLMClient

logger = logging.getLogger(__name__)


class HFInferenceClient(BaseLLMClient):
    """
    Async client for Hugging Face Inference Router (OpenAI-compatible chat completions).
    Routes LLM requests to HF_API_URL (default: https://router.huggingface.co/v1/chat/completions)
    for HF_MODEL (default: meta-llama/Llama-3.2-1B-Instruct) instead of local Ollama.
    """

    def __init__(
        self,
        api_url: str | None = None,
        model: str | None = None,
        token: str | None = None,
        timeout: float | None = None,
    ):
        self.api_url = (api_url or settings.HF_API_URL).strip()
        self.model = (model or settings.HF_MODEL).strip()
        self.token = (token if token is not None else settings.HF_TOKEN).strip()
        self.timeout = timeout or settings.HF_TIMEOUT_SECONDS

    def _headers(self) -> dict[str, str]:
        if not self.token:
            raise RuntimeError("HF_TOKEN is not configured for Hugging Face Inference API")
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def is_available(self, cache_ttl: float = 10.0) -> bool:
        return bool(self.api_url and self.model and self.token)

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = False,
        timeout: float | None = None,
        **kwargs: Any,
    ) -> str:
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return await self.chat(
            messages=messages,
            json_mode=json_mode,
            timeout=timeout,
            max_tokens=kwargs.get("num_predict", 256),
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        json_mode: bool = False,
        timeout: float | None = None,
        **kwargs: Any,
    ) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.0),
            "max_tokens": kwargs.get("max_tokens", 256),
            "stream": False,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        eff_timeout = httpx.Timeout(timeout or self.timeout, connect=5.0)
        async with httpx.AsyncClient(timeout=eff_timeout) as client:
            response = await client.post(self.api_url, headers=self._headers(), json=payload)
            if response.status_code >= 400:
                logger.warning("HF Inference API error HTTP %s", response.status_code)
                response.raise_for_status()
            data = response.json()
            choices = data.get("choices") or []
            if not choices:
                return ""
            return (choices[0].get("message") or {}).get("content", "").strip()

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        timeout: float | None = None,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.0),
            "max_tokens": kwargs.get("max_tokens", 256),
            "stream": True,
        }
        eff_timeout = httpx.Timeout(timeout or self.timeout, connect=5.0)
        async with httpx.AsyncClient(timeout=eff_timeout) as client:
            async with client.stream("POST", self.api_url, headers=self._headers(), json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    trimmed = line.strip()
                    if not trimmed.startswith("data:"):
                        continue
                    data_str = trimmed[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = (chunk.get("choices") or [{}])[0].get("delta", {}).get("content", "")
                        if delta:
                            yield delta
                    except json.JSONDecodeError:
                        continue

    async def stream_generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        timeout: float = 12.0,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        async for token in self.stream_chat(messages=messages, timeout=timeout, max_tokens=kwargs.get("num_predict", 256)):
            yield token

    async def check_health(self) -> dict[str, Any]:
        """Report Hugging Face Inference endpoint and token readiness without exposing secrets."""
        configured = bool(self.api_url and self.model and self.token)
        return {
            "status": "healthy" if configured else "unhealthy",
            "provider": "huggingface",
            "api_url": self.api_url,
            "model_configured": self.model,
            "model_available": configured,
            "token_configured": bool(self.token),
        }
