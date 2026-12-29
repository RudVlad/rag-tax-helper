import pytest
from langchain_core.messages import AIMessage

from ai.graph import build_graph
from ai.handoff import hand_off_to_pit37, hand_off_to_rag

CONFIG = {"configurable": {"thread_id": "test"}}


def answering_rag(state):
    return {"messages": [AIMessage("RAG")]}


def answering_pit37(state):
    return {"messages": [AIMessage("PIT-37")], "mode": "pit37", "facts": {"test": 1}}


def send(graph, text):
    return graph.invoke({"messages": [("user", text)]}, CONFIG)


def start_pit37(graph):
    send(graph, "Pomóż mi wypełnić PIT-37")
    return send(graph, "tak")


def test_rag_asks_for_consent_before_pit37():
    graph = build_graph(hand_off_to_pit37, answering_pit37)

    state = send(graph, "Chcę się rozliczyć")
    assert state["mode"] == "general"
    assert state["awaiting_consent"] is True

    state = send(graph, "tak")
    assert state["mode"] == "pit37"
    assert state["messages"][-1].text == "PIT-37"


def test_rag_returns_message_to_pit37_without_second_consent():
    graph = build_graph(hand_off_to_pit37, answering_pit37)
    start_pit37(graph)

    state = send(graph, "Może być 3000?")

    assert state["mode"] == "pit37"
    assert state["messages"][-1].text == "PIT-37"


def test_pit37_hands_off_to_rag_without_consent_and_keeps_facts():
    def pit37(state):
        if state["messages"][-1].text == "nie rozumiem kosztów":
            return hand_off_to_rag(state)
        return answering_pit37(state)

    graph = build_graph(answering_rag, pit37)
    start_pit37(graph)

    state = send(graph, "nie rozumiem kosztów")
    assert state["messages"][-1].text == "RAG"
    assert state["mode"] == "pit37"
    assert state["facts"] == {"test": 1}

    assert send(graph, "3000")["messages"][-1].text == "PIT-37"


@pytest.mark.parametrize("text", ["3000", "Co to jest ulga?"])
def test_second_handoff_in_one_turn_asks_the_user(text):
    graph = build_graph(hand_off_to_pit37, hand_off_to_rag)
    start_pit37(graph)

    state = send(graph, text)

    assert state["mode"] == "pit37"
    assert "Napisz to inaczej" in state["messages"][-1].text
