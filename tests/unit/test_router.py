import json

import httpx
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

import ai.router
from ai.graph import route
from ai.router import detect_intent


@pytest.fixture
def requests(monkeypatch):
    """Podmienia sieć: model zawsze wybiera `question`. Zwraca listę wysłanych zapytań."""
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        content = {"type": "output_text", "text": '{"intent": "question"}', "annotations": []}
        message = {
            "type": "message",
            "id": "msg_test",
            "role": "assistant",
            "status": "completed",
            "content": [content],
        }
        body = {
            "id": "resp_test",
            "object": "response",
            "created_at": 0,
            "model": "test",
            "output": [message],
            "parallel_tool_calls": False,
            "tool_choice": "auto",
            "tools": [],
        }
        return httpx.Response(200, json=body)

    def fake_client(**kwargs):
        http_client = httpx.Client(transport=httpx.MockTransport(handler))
        return ChatOpenAI(api_key="test", http_client=http_client, **kwargs)

    monkeypatch.setattr(ai.router, "ChatOpenAI", fake_client)
    return sent


def test_model_gets_history_mode_and_allowed_values(requests):
    messages = [
        HumanMessage("Policz mój podatek"),
        AIMessage("Podaj przychód"),
        HumanMessage("Co?"),
    ]

    assert detect_intent(messages, "pit37", False) == "question"

    request = requests[0]
    assert [item["role"] for item in request["input"]] == ["system", "user", "assistant", "user"]
    assert request["input"][-1]["content"] == "Co?"
    assert "Obecny tryb: pit37" in json.dumps(request["input"][0], ensure_ascii=False)
    assert request["store"] is False
    assert "unclear" in json.dumps(request["text"]["format"]["schema"])


def test_only_recent_messages_are_sent(requests):
    detect_intent([HumanMessage(str(number)) for number in range(20)], "general", False)

    history = requests[0]["input"][1:]
    assert [item["content"] for item in history] == ["14", "15", "16", "17", "18", "19"]


@pytest.mark.parametrize(
    ("answer", "mode", "awaiting_consent", "expected"),
    [
        ("consent_yes", "general", True, "consent_yes"),
        ("consent_yes", "general", False, "unclear"),
        ("consent_no", "general", False, "unclear"),
        ("exit", "pit37", False, "exit"),
        ("exit", "general", False, "unclear"),
    ],
)
def test_impossible_decisions_are_rejected(monkeypatch, answer, mode, awaiting_consent, expected):
    monkeypatch.setattr(ai.router, "ask_model", lambda *args: answer)

    assert detect_intent([HumanMessage("test")], mode, awaiting_consent) == expected


def test_unclear_message_asks_the_user():
    assert route({"intent": "unclear", "mode": "pit37"}) == "clarify"
