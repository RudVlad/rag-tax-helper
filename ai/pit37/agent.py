"""Agent PIT-37: pomaga wypełnić zeznanie. UWAGA: to jest zaślepka."""

from langchain_core.messages import AIMessage
from langgraph.types import Command

from ai.models.chat_state import ChatState


def pit37(state: ChatState) -> dict | Command:
    """Zwraca `messages`, `mode` i w `facts` tylko nowo zebrane dane.

    Gdy wiadomość jest pytaniem o przepisy, zwraca `hand_off_to_rag(state)`.
    """
    return {"messages": [AIMessage("[ZAŚLEPKA] Agent PIT-37")], "mode": "pit37"}
