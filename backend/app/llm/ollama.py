import json
import logging
import time
from typing import AsyncGenerator, Any
import httpx
from backend.app.core.config import settings
from backend.app.llm.base import BaseLLMClient
from backend.app.llm.hf_client import HFInferenceClient

logger = logging.getLogger(__name__)

class OllamaClient(BaseLLMClient):
    """
    Robust local Ollama client using asynchronous httpx.
    Supports single retry, streaming, and native JSON mode.
    """
    _availability_cache: tuple[float, bool] | None = None

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None
    ):
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.model = model or settings.OLLAMA_MODEL
        self.fallback_model = settings.OLLAMA_FALLBACK_MODEL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT_SECONDS

    async def is_available(self, cache_ttl: float = 10.0) -> bool:
        now = time.time()
        if OllamaClient._availability_cache is not None:
            ts, status = OllamaClient._availability_cache
            if now - ts < cache_ttl:
                return status

        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(2.0, connect=1.0), trust_env=False) as client:
                res = await client.get(f"{self.base_url}/api/tags")
                available = (res.status_code == 200)
        except Exception:
            available = False

        OllamaClient._availability_cache = (now, available)
        return available

    async def _post_with_retry(self, endpoint: str, payload: dict[str, Any], stream: bool = False) -> httpx.Response:
        url = f"{self.base_url}{endpoint}"
        async with httpx.AsyncClient(timeout=self.timeout, trust_env=False) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response
            except (httpx.ConnectError, httpx.TimeoutException, httpx.HTTPStatusError) as e:
                logger.warning("Ollama primary attempt failed on %s: %s. Retrying once...", endpoint, e)
                # Retry once
                try:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    return response
                except Exception as retry_err:
                    logger.error("Ollama retry attempt failed: %s", retry_err)
                    raise RuntimeError(f"Ollama server unreachable or error: {retry_err}") from retry_err

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = False,
        timeout: float | None = None,
        **kwargs: Any
    ) -> str:
        if not await self.is_available():
            raise RuntimeError("Ollama server is offline or unreachable")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {"temperature": 0.0, "seed": 42, "num_predict": kwargs.get("num_predict", 192)},
        }
        if settings.OLLAMA_NUM_THREAD:
            payload["options"]["num_thread"] = settings.OLLAMA_NUM_THREAD
        if system_prompt:
            payload["system"] = system_prompt
        if json_mode:
            payload["format"] = "json"

        url = f"{self.base_url}/api/generate"
        eff_timeout = httpx.Timeout(timeout or self.timeout, connect=1.0)
        async with httpx.AsyncClient(timeout=eff_timeout, trust_env=False) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
            except (httpx.ConnectError, httpx.TimeoutException, httpx.HTTPStatusError) as e:
                logger.warning("Ollama primary generate failed: %s.", e)
                # If connect error, don't retry immediately
                if isinstance(e, httpx.ConnectError):
                    raise RuntimeError(f"Ollama server unreachable: {e}") from e
                if self.fallback_model:
                    payload["model"] = self.fallback_model
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()

    async def stream_generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        timeout: float = 12.0,
        **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "keep_alive": "10m",
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            content = chunk.get("response", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue

    async def chat(
        self,
        messages: list[dict[str, str]],
        json_mode: bool = False,
        **kwargs: Any
    ) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }
        if json_mode:
            payload["format"] = "json"

        response = await self._post_with_retry("/api/chat", payload)
        data = response.json()
        return data.get("message", {}).get("content", "").strip()

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.timeout, trust_env=False) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            content = chunk.get("message", {}).get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue

    async def check_health(self) -> dict[str, Any]:
        """Check if Ollama server is running and model is available."""
        async with httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=2.0), trust_env=False) as client:
            try:
                ver_res = await client.get(f"{self.base_url}/api/version")
                ver = ver_res.json().get("version", "unknown") if ver_res.status_code == 200 else "unreachable"
                tags_res = await client.get(f"{self.base_url}/api/tags")
                models = [m.get("name") for m in tags_res.json().get("models", [])] if tags_res.status_code == 200 else []
                available = self.model in models or f"{self.model}:latest" in models
                return {
                    "status": "healthy" if available and ver_res.is_success else "unhealthy",
                    "version": ver,
                    "model_configured": self.model,
                    "model_available": available,
                    "available_models": models
                }
            except Exception as e:
                return {
                    "status": "unhealthy",
                    "error": type(e).__name__
                }

def build_llm_client() -> BaseLLMClient:
    if settings.LLM_PROVIDER.strip().lower() == "hf":
        return HFInferenceClient()
    return OllamaClient()


ollama_client: BaseLLMClient = build_llm_client()
