"""Stan rozmowy wspólny dla grafu i agentów."""

import operator
from typing import Annotated, Literal

from langgraph.graph import MessagesState

Intent = Literal["question", "pit37", "consent_yes", "consent_no", "exit", "unclear"]


class ChatState(MessagesState):
    mode: Literal["general", "pit37"]
    facts: Annotated[dict, operator.or_]
    awaiting_consent: bool
    handed_off: bool
    intent: Intent
    sources: list[dict]
    awaiting_confirmation: bool
