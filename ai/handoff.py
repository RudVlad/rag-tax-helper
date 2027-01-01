"""Przekazanie wiadomości drugiemu agentowi, gdy router wybrał złego.

W jednej turze można przekazać wiadomość tylko raz. Druga próba kończy się dopytaniem
użytkownika, więc agenci nie mogą odsyłać jej sobie w kółko.
"""

from langgraph.types import Command

from ai.models.chat_state import ChatState


def hand_off_to_rag(state: ChatState) -> Command:
    """Dla agenta PIT-37: wiadomość jest pytaniem o przepisy. Nie wymaga zgody."""
    if state["handed_off"]:
        return Command(goto="clarify")
    return Command(
        goto="rag", update={"mode": "pit37", "handed_off": True, "awaiting_confirmation": False}
    )


def hand_off_to_pit37(state: ChatState) -> Command:
    """Dla agenta RAG: wiadomość dotyczy wypełniania PIT-37.

    W trybie `general` najpierw pyta o zgodę. W trybie `pit37` użytkownik już ją wyraził.
    """
    if state["handed_off"]:
        return Command(goto="clarify")
    target = "pit37" if state["mode"] == "pit37" else "ask_consent"
    return Command(goto=target, update={"handed_off": True})
