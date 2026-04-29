import os

import pytest


@pytest.mark.skipif(
    not os.environ.get("GEMINI_API_KEY"),
    reason="GEMINI_API_KEY not set",
)
def test_get_llm_smoke():
    from app.agent.llm import get_llm

    get_llm.cache_clear()
    resp = get_llm().invoke("Reply with the single word PONG.")
    text = resp.content if hasattr(resp, "content") else str(resp)
    assert isinstance(text, str)
    assert text.strip()


def test_get_llm_returns_chat_model_class(monkeypatch):
    """Imports succeed and the wrapper returns a langchain_google_genai instance."""
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key-for-import")
    from app.agent.llm import get_llm
    from app.core.config import get_settings

    get_settings.cache_clear()
    get_llm.cache_clear()
    llm = get_llm()
    # Don't actually call the model; just check the class wiring.
    from langchain_google_genai import ChatGoogleGenerativeAI

    assert isinstance(llm, ChatGoogleGenerativeAI)
