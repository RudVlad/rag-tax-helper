"""Testy czatu bez przeglądarki i bez backendu."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from frontend import api_client
from frontend.api_client import BackendError, ChatResponse, Source

APP_PATH = Path(__file__).parents[2] / "frontend" / "app.py"


@pytest.fixture
def calls(monkeypatch):
    """Podmienia backend i zapisuje, co frontend do niego wysłał."""
    sent = []

    def fake_send_message(session_id, message):
        sent.append((session_id, message))
        if message == "awaria":
            raise BackendError("Zmyślona awaria")
        return ChatResponse(
            answer=f"Odpowiedź na: {message}",
            sources=[Source(title="Źródło", url="https://example.invalid/", tax_year=2026)],
            mode="pit37",
        )

    monkeypatch.setattr(api_client, "send_message", fake_send_message)
    return sent


@pytest.fixture
def app(calls):
    return AppTest.from_file(str(APP_PATH), default_timeout=30).run()


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()


def test_shows_answer_source_and_mode(app, calls):
    app.chat_input[0].set_value("Pytanie").run()

    assert not app.exception
    assert [message.name for message in app.chat_message] == ["user", "assistant"]
    texts = [element.value for element in app.markdown]
    assert "Odpowiedź na: Pytanie" in texts
    assert "- [Źródło](https://example.invalid/), rok podatkowy 2026" in texts
    assert "**Pomocnik PIT-37**" in texts
    assert len(calls) == 1


def test_example_question_is_sent(app, calls):
    click(app, "Do kiedy trzeba złożyć PIT-37?")

    assert [message for _, message in calls] == ["Do kiedy trzeba złożyć PIT-37?"]


def test_session_id_changes_only_in_new_conversation(app, calls):
    app.chat_input[0].set_value("Pierwsze").run()
    app.chat_input[0].set_value("Drugie").run()
    click(app, "Nowa rozmowa")
    assert not app.chat_message
    app.chat_input[0].set_value("Trzecie").run()

    first, second, third = [session_id for session_id, _ in calls]
    assert first == second != third


def test_error_is_shown_and_chat_still_works(app, calls):
    app.chat_input[0].set_value("awaria").run()
    assert [error.value for error in app.error] == ["Zmyślona awaria"]

    app.chat_input[0].set_value("Pytanie").run()
    assert "Odpowiedź na: Pytanie" in [element.value for element in app.markdown]
