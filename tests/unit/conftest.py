import re

import pytest

import ai.graph


def keyword_intent(messages, mode, awaiting_consent):
    """Proste reguły zamiast modelu, żeby testy grafu działały bez klucza i sieci."""
    text = messages[-1].text.lower().strip()
    if awaiting_consent and re.match(r"tak\b", text):
        return "consent_yes"
    if awaiting_consent and re.match(r"nie\b", text):
        return "consent_no"
    if mode == "pit37":
        if "wróć" in text or "wróci" in text:
            return "exit"
        return "question" if "?" in text else "pit37"
    if any(word in text for word in ("wypełni", "oblicz", "policz")):
        return "pit37"
    return "question"


@pytest.fixture(autouse=True)
def fake_router(monkeypatch):
    monkeypatch.setattr(ai.graph, "detect_intent", keyword_intent)
