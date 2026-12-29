"""Agent RAG: odpowiada na pytania o PIT. UWAGA: to jest zaślepka."""

from langchain_core.messages import AIMessage
from langgraph.types import Command

from ai.models.chat_state import ChatState


def rag(state: ChatState) -> dict | Command:
    """Zwraca `messages` i `sources`. Nie może zmieniać `mode` ani `facts`.

    Gdy wiadomość dotyczy wypełniania PIT-37, zwraca `hand_off_to_pit37(state)`.
    """
    return {"messages": [AIMessage("[ZAŚLEPKA] Agent RAG")]}
