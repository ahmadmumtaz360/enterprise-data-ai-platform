import httpx
import pytest

from platform_app.llm import generate


def test_paid_provider_disabled(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "false")
    with pytest.raises(RuntimeError, match="disabled"):
        generate("question", [])


def test_provider_request_is_bounded_and_usage_reported(monkeypatch):
    monkeypatch.setenv("LLM_ENABLED", "true")
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.setenv("OPENAI_MODEL", "configured-test-model")

    def post(url, **kwargs):
        assert url == "https://api.openai.com/v1/responses"
        assert kwargs["json"]["store"] is False
        assert kwargs["json"]["max_output_tokens"] == 500
        assert "tools" not in kwargs["json"]
        assert len(kwargs["json"]["input"]) < 7100
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={
                "output": [
                    {"content": [{"type": "output_text", "text": "Correct source amounts."}]}
                ],
                "usage": {"input_tokens": 20, "output_tokens": 5},
            },
        )

    monkeypatch.setattr(httpx, "post", post)
    result = generate("a" * 3000, [{"source": "amounts.md", "text": "b" * 10000}])
    assert result["input_tokens"] == 20
    assert result["provider_cost_usd"] is None
