from types import SimpleNamespace

import pytest

from backend.core.llm_gateway import gateway


# Make a fake reply from the LLM server with a given status code
def fake_reply(status):
    data = {
        "choices": [{"message": {"content": "Hello there"}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 3},
    }
    return SimpleNamespace(status_code=status, text="error text", json=lambda: data)


# Replace the internet call, the database save and the waiting with fakes
def use_fakes(monkeypatch, replies):
    monkeypatch.setattr(gateway.httpx, "post", lambda *args, **kwargs: replies.pop(0))
    monkeypatch.setattr(gateway, "save_usage", lambda *args: None)
    monkeypatch.setattr(gateway.time, "sleep", lambda seconds: None)


# A good reply should come back as plain text
def test_generate_returns_answer(monkeypatch):
    use_fakes(monkeypatch, [fake_reply(200)])
    assert gateway.generate("Hi") == "Hello there"


# One busy error (503), then a good reply: the retry should save the day
def test_generate_retries(monkeypatch):
    use_fakes(monkeypatch, [fake_reply(503), fake_reply(200)])
    assert gateway.generate("Hi") == "Hello there"


# Three busy errors in a row: generate should stop with an error
def test_generate_gives_up(monkeypatch):
    use_fakes(monkeypatch, [fake_reply(503), fake_reply(503), fake_reply(503)])
    with pytest.raises(RuntimeError):
        gateway.generate("Hi")