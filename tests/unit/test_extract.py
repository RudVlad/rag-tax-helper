import json
from decimal import Decimal

import httpx
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

import ai.pit37.extract
from ai.models.extracted_facts import ExtractedFacts
from ai.pit37.extract import extract_facts
from ai.pit37.steps import STEPS

FLAGS = {"needs_help", "is_question", "confirms", "wants_exit"}


@pytest.fixture
def model(monkeypatch):
    """Podmienia sieć. W `answer` ustawia się odpowiedź modelu, a w `sent` są zapytania."""
    answer = dict.fromkeys(ExtractedFacts.model_fields) | dict.fromkeys(FLAGS, False)
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        content = {"type": "output_text", "text": json.dumps(answer), "annotations": []}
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

    monkeypatch.setattr(ai.pit37.extract, "ChatOpenAI", fake_client)
    return answer, sent


def test_extracted_fields_match_steps():
    assert set(ExtractedFacts.model_fields) - FLAGS == {step.name for step in STEPS}


def test_only_given_facts_are_returned(model):
    answer, _ = model
    answer.update(income=50000.1, costs=0, has_children=False)

    facts, _ = extract_facts([HumanMessage("test")])

    assert facts == {"income": Decimal("50000.1"), "costs": Decimal(0), "has_children": False}


def test_negative_values_are_skipped(model):
    answer, _ = model
    answer.update(income=-1, children_count=-2, costs=3000)

    facts, _ = extract_facts([HumanMessage("test")])

    assert facts == {"costs": Decimal(3000)}


def test_flags_are_not_facts(model):
    answer, _ = model
    answer.update(is_question=True)

    facts, extracted = extract_facts([HumanMessage("Co to są koszty?")])

    assert facts == {}
    assert extracted.is_question is True


def test_model_gets_only_last_question_and_answer(model):
    _, sent = model
    messages = [
        HumanMessage("50000"),
        AIMessage("Jakie były koszty uzyskania przychodu?"),
        HumanMessage("3000"),
    ]

    extract_facts(messages)

    assert [item["role"] for item in sent[0]["input"]] == ["system", "assistant", "user"]
    assert sent[0]["input"][-1]["content"] == "3000"
    assert sent[0]["store"] is False
