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


def test_question_goes_to_rag(send):
    state = send("Do kiedy trzeba złożyć PIT-37?")

    assert state["mode"] == "general"
    assert "Agent RAG" in state["messages"][-1].text


def test_sources_are_cleared_before_next_answer(send, config):
    send("Czy przysługuje mi ulga?")
    graph.update_state(config, {"sources": [{"title": "test"}]}, as_node="rag")

    assert send("Pomóż mi wypełnić PIT-37")["sources"] == []
