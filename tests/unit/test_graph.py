import uuid

import pytest

from ai.graph import graph


@pytest.fixture
def config():
    """Nowa rozmowa dla każdego testu."""
    return {"configurable": {"thread_id": str(uuid.uuid4())}}


@pytest.fixture
def send(config):
    return lambda text: graph.invoke({"messages": [("user", text)]}, config)


def start_pit37(send):
    send("Pomóż mi wypełnić PIT-37")
    return send("tak")


def test_question_goes_to_rag(send):
    state = send("Do kiedy trzeba złożyć PIT-37?")

    assert state["mode"] == "general"
    assert "Agent RAG" in state["messages"][-1].text


def test_pit37_starts_only_after_consent(send):
    assert send("Pomóż mi wypełnić PIT-37")["mode"] == "general"
    assert send("nie")["mode"] == "general"

    state = start_pit37(send)
    assert state["mode"] == "pit37"
    assert "Agent PIT-37" in state["messages"][-1].text


def test_question_during_pit37_keeps_mode_and_facts(send, config):
    start_pit37(send)
    graph.update_state(config, {"facts": {"test": 1}}, as_node="pit37")

    state = send("Co to są koszty uzyskania przychodu?")
    assert "Agent RAG" in state["messages"][-1].text
    assert state["mode"] == "pit37"
    assert state["facts"] == {"test": 1}

    state = send("3000")
    assert "Agent PIT-37" in state["messages"][-1].text
    assert state["facts"] == {"test": 1}


def test_new_facts_are_added_to_old_ones(send, config):
    start_pit37(send)
    graph.update_state(config, {"facts": {"first": 1}}, as_node="pit37")
    graph.update_state(config, {"facts": {"second": 2}}, as_node="pit37")

    assert graph.get_state(config).values["facts"] == {"first": 1, "second": 2}


def test_leaving_pit37_keeps_facts(send, config):
    start_pit37(send)
    graph.update_state(config, {"facts": {"test": 1}}, as_node="pit37")

    state = send("Chcę wrócić do zwykłych pytań")

    assert state["mode"] == "general"
    assert state["facts"] == {"test": 1}


def test_sources_are_cleared_before_next_answer(send, config):
    send("Czy przysługuje mi ulga?")
    graph.update_state(config, {"sources": [{"title": "test"}]}, as_node="rag")

    assert send("Pomóż mi wypełnić PIT-37")["sources"] == []


def test_conversations_are_separate(send):
    start_pit37(send)
    other = {"configurable": {"thread_id": str(uuid.uuid4())}}

    state = graph.invoke({"messages": [("user", "Czy przysługuje mi ulga?")]}, other)

    assert state["mode"] == "general"
