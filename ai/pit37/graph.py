"""Podgraf agenta PIT-37: zbiera dane, prosi o potwierdzenie i liczy."""

from typing import Literal

from langchain_core.messages import AIMessage
from langgraph.graph import END, START, StateGraph

from ai.models.chat_state import ChatState
from ai.models.extracted_facts import ExtractedFacts
from ai.pit37.extract import extract_facts
from ai.pit37.steps import STEPS, next_step
from ai.tools.check_reliefs import check_reliefs
from ai.tools.tax_calculator import tax_calculator


class Pit37State(ChatState):
    needs_help: bool
    is_question: bool
    wants_exit: bool
    confirmed: bool


def extract(state: Pit37State) -> dict:
    facts, extracted = extract_facts(state["messages"])
    return {
        "facts": facts,
        "needs_help": extracted.needs_help,
        "is_question": extracted.is_question and not extracted.needs_help,
        "wants_exit": extracted.wants_exit,
        "confirmed": state.get("awaiting_confirmation", False) and extracted.confirms and not facts,
        "awaiting_confirmation": False,
    }


def route(state: Pit37State) -> Literal["ask", "explain", "confirm", "calculate", "__end__"]:
    if state["is_question"] or state["wants_exit"]:
        return END
    if next_step(state["facts"]):
        return "explain" if state["needs_help"] else "ask"
    if state["confirmed"]:
        return "calculate"
    return "confirm"


def ask(state: Pit37State) -> dict:
    return {"messages": [AIMessage(next_step(state["facts"]).question)]}


def explain(state: Pit37State) -> dict:
    step = next_step(state["facts"])
    return {"messages": [AIMessage(f"{step.help}\n\n{step.question}")]}


def confirm(state: Pit37State) -> dict:
    lines = []
    for step in STEPS:
        if step.name in state["facts"]:
            value = state["facts"][step.name]
            if isinstance(value, bool):
                value = "tak" if value else "nie"
            lines.append(f"- {ExtractedFacts.model_fields[step.name].description}: {value}")
    answer = "Sprawdź dane:\n" + "\n".join(lines) + "\n\nCzy wszystko się zgadza?"
    return {"messages": [AIMessage(answer)], "awaiting_confirmation": True}


def calculate(state: Pit37State) -> dict:
    reliefs = check_reliefs.invoke({"facts": state["facts"]})
    tax = tax_calculator.invoke({"facts": state["facts"]})
    return {"messages": [AIMessage(f"{reliefs}\n\n{tax}")]}


builder = StateGraph(Pit37State)
builder.add_node("extract", extract)
builder.add_edge(START, "extract")
builder.add_conditional_edges("extract", route)
for node in (ask, explain, confirm, calculate):
    builder.add_node(node.__name__, node)
    builder.add_edge(node.__name__, END)

pit37_graph = builder.compile()
