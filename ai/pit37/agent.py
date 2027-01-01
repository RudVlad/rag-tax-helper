"""Agent PIT-37: pomaga wypełnić zeznanie. UWAGA: to jest zaślepka."""

from langgraph.types import Command

from ai.handoff import hand_off_to_rag
from ai.models.chat_state import ChatState
from ai.pit37.graph import pit37_graph


def pit37(state: ChatState) -> dict | Command:
    result = pit37_graph.invoke(state)
    if result["is_question"]:
        return hand_off_to_rag(state)
    if result["wants_exit"]:
        return Command(goto="leave_pit37", update={"awaiting_confirmation": False})
    return {
        "mode": "pit37",
        "messages": result["messages"],
        "facts": result["facts"],
        "awaiting_confirmation": result["awaiting_confirmation"],
    }
