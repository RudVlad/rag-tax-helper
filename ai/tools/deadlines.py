from langchain_core.tools import tool


@tool
def deadlines(query: str) -> str:
    """[ZAŚLEPKA]"""
    return "[ZAŚLEPKA] deadlines"
