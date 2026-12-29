from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

import backend.main
from frontend.api_client import ChatResponse

client = TestClient(backend.main.app)


def send(session_id, message):
    response = client.post("/chat", json={"session_id": session_id, "message": message})
    assert response.status_code == 200
    return ChatResponse.model_validate_json(response.content)


def test_chat_remembers_the_conversation():
    assert send("chat-1", "Pomóż mi wypełnić PIT-37").mode == "general"
    assert send("chat-1", "tak").mode == "pit37"
    assert send("chat-2", "Czy przysługuje mi ulga?").mode == "general"


def test_chat_returns_sources(monkeypatch):
    source = {"title": "Źródło", "url": "https://example.invalid/", "tax_year": 2026}
    result = {"messages": [AIMessage("Odpowiedź")], "sources": [source], "mode": "general"}
    fake_graph = SimpleNamespace(invoke=lambda state, config: result)
    monkeypatch.setattr(backend.main, "graph", fake_graph)

    assert send("chat-3", "Pytanie").sources[0].model_dump() == source


@pytest.mark.parametrize("body", [{}, {"session_id": "chat-4"}])
def test_missing_fields_are_rejected(body):
    assert client.post("/chat", json=body).status_code == 422
