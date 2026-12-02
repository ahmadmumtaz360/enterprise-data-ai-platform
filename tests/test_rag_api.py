from pathlib import Path

from fastapi.testclient import TestClient

from platform_app.api import create_app
from platform_app.pipeline import ingest
from platform_app.rag import KnowledgeBase, embed


def test_incremental_index_and_delete(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    file = folder / "amount.md"
    file.write_text("Invalid negative amounts require source correction.")
    kb = KnowledgeBase()
    try:
        assert kb.index(folder)["updated_chunks"] == 1
        assert kb.index(folder)["updated_chunks"] == 0
        assert kb.answer("invalid amounts")["sources"] == ["amount.md"]
        file.unlink()
        assert kb.index(folder)["deleted_chunks"] == 1
        assert kb.answer("invalid amounts")["sources"] == []
    finally:
        kb.close()
    assert embed("amount") == embed("amount")


def test_api_auth_summary_assistant(engine, order, monkeypatch):
    monkeypatch.setenv("API_KEY", "test-only-credential")
    monkeypatch.setenv("LLM_ENABLED", "false")
    ingest(engine, [order], "test")
    kb = KnowledgeBase()
    try:
        with TestClient(create_app(engine, kb)) as client:
            assert client.get("/health").status_code == 200
            assert client.get("/v1/summary").status_code == 401
            headers = {"Authorization": "Bearer test-only-credential"}
            data = client.get("/v1/summary", headers=headers).json()
            assert data["silver_orders"] == 1
            assert data["gold"][0]["revenue_cents"] == 1025
            answer = client.post(
                "/v1/assistant",
                headers=headers,
                json={"question": "How do I fix invalid negative amounts?"},
            ).json()
            assert "amounts.md" in answer["sources"]
            assert answer["provider_cost_usd"] == 0
            assert client.get("/metrics", headers=headers).status_code == 200
            assert client.get("/").status_code == 200
            monkeypatch.delenv("API_KEY")
            assert client.get("/v1/summary", headers=headers).status_code == 503
    finally:
        kb.close()


def test_runbook_retrieval_evaluation():
    kb = KnowledgeBase()
    try:
        kb.index(Path("docs/runbooks"))
        for question, expected in [
            ("invalid negative amounts", "amounts.md"),
            ("duplicate orders replay", "duplicates.md"),
            ("invalid timestamps timezone", "timestamps.md"),
        ]:
            assert kb.retrieve(question, limit=1)[0]["source"] == expected
    finally:
        kb.close()
