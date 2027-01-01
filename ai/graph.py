"""Graf rozmowy: router kieruje każdą wiadomość do RAG albo do agenta PIT-37.

O wyborze decyduje model w `ai/router.py`. Agenci są w `ai/rag/agent.py` i `ai/pit37/agent.py`.
"""

from collections.abc import Callable
from typing import Literal

from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ai.models.chat_state import ChatState
from ai.pit37.agent import pit37
from ai.rag.agent import rag
from ai.router import detect_intent


def router(state: ChatState) -> dict:
    mode = state.get("mode", "general")
    if mode == "pit37":
        intent = "pit37"
    else:
        intent = detect_intent(state["messages"], mode, state.get("awaiting_consent", False))
    return {
        "mode": mode,
        "intent": intent,
        "awaiting_consent": False,
        "handed_off": False,
        "sources": [],
    }


def route(
    state: ChatState,
) -> Literal["rag", "ask_consent", "declined", "pit37", "leave_pit37", "clarify"]:
    if state["intent"] == "unclear":
        return "clarify"
    if state["intent"] == "question":
        return "rag"
    if state["intent"] == "exit":
        return "leave_pit37"
    if state["intent"] == "consent_no":
        return "declined"
    if state["intent"] == "consent_yes" or state["mode"] == "pit37":
        return "pit37"
    return "ask_consent"


def ask_consent(state: ChatState) -> dict:
    answer = "Mogę pomóc wypełnić PIT-37 krok po kroku. Przejść do pomocnika? (tak/nie)"
    return {"messages": [AIMessage(answer)], "awaiting_consent": True}


def declined(state: ChatState) -> dict:
    return {"messages": [AIMessage("Dobrze, zostajemy przy zwykłych pytaniach o PIT.")]}


def leave_pit37(state: ChatState) -> dict:
    answer = "Wracamy do zwykłych pytań. Podane dane do PIT-37 pamiętam do końca tej rozmowy."
    return {"messages": [AIMessage(answer)], "mode": "general"}


def clarify(state: ChatState) -> dict:
    answer = "Nie wiem, czy pytasz o przepisy, czy podajesz dane do PIT-37. Napisz to inaczej."
    return {"messages": [AIMessage(answer)]}


def build_graph(rag_agent: Callable, pit37_agent: Callable) -> CompiledStateGraph:
    """Składa graf z podanych agentów, więc testy mogą podstawić własnych."""
    nodes = {
        "rag": rag_agent,
        "pit37": pit37_agent,
        "ask_consent": ask_consent,
        "declined": declined,
        "leave_pit37": leave_pit37,
        "clarify": clarify,
    }
    builder = StateGraph(ChatState)
    builder.add_node("router", router)
    builder.add_edge(START, "router")
    builder.add_conditional_edges("router", route)
    for name, node in nodes.items():
        builder.add_node(name, node)
        builder.add_edge(name, END)
    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph(rag, pit37)
