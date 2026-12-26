import httpx
import pytest

from backend.app.core.config import settings
from backend.app.llm.hf_client import HFInferenceClient
from backend.app.llm.ollama import OllamaClient, build_llm_client


@pytest.mark.asyncio
async def test_hf_client_posts_to_router_url(monkeypatch):
    captured = {}

    async def mock_post(self, url, headers=None, json=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "CJN helps candidates showcase skills."}}]},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    client = HFInferenceClient(
        api_url="https://router.huggingface.co/v1/chat/completions",
        model="meta-llama/Llama-3.2-1B-Instruct",
        token="hf_test_token",
    )
    out = await client.generate("What is CJN?", system_prompt="Be concise.", num_predict=64)

    assert out == "CJN helps candidates showcase skills."
    assert captured["url"] == "https://router.huggingface.co/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer hf_test_token"
    assert captured["json"]["model"] == "meta-llama/Llama-3.2-1B-Instruct"
    assert captured["json"]["max_tokens"] == 64
    assert captured["json"]["messages"][0] == {"role": "system", "content": "Be concise."}
    assert captured["json"]["messages"][1] == {"role": "user", "content": "What is CJN?"}


@pytest.mark.asyncio
async def test_hf_client_requires_token_and_reports_health():
    client = HFInferenceClient(token="")
    health = await client.check_health()
    assert health["status"] == "unhealthy"
    assert health["provider"] == "huggingface"
    assert health["model_configured"] == "meta-llama/Llama-3.2-1B-Instruct"
    assert health["token_configured"] is False

    with pytest.raises(RuntimeError, match="HF_TOKEN"):
        await client.generate("hello")


def test_build_llm_client_selects_hf_by_default(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "hf")
    assert isinstance(build_llm_client(), HFInferenceClient)

    monkeypatch.setattr(settings, "LLM_PROVIDER", "ollama")
    assert isinstance(build_llm_client(), OllamaClient)
