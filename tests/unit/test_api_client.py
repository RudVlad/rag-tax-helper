import json

import httpx
import pytest

from frontend.api_client import BackendError, send_message

VALID_RESPONSE = {
    "answer": "[DANE TESTOWE] Odpowiedź",
    "sources": [{"title": "Źródło", "url": "https://example.invalid/", "tax_year": 2026}],
    "mode": "pit37",
}


def use_backend(monkeypatch, handler):
    """Podmienia sieć na funkcję `handler`, więc testy nie potrzebują serwera."""
    client = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(httpx, "post", client.post)


def test_sends_agreed_request_and_reads_response(monkeypatch):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json=VALID_RESPONSE)

    use_backend(monkeypatch, handler)
    monkeypatch.setenv("BACKEND_URL", "http://backend.invalid/")

    response = send_message("abc123", "Pytanie")

    assert str(requests[0].url) == "http://backend.invalid/chat"
    assert json.loads(requests[0].content) == {"session_id": "abc123", "message": "Pytanie"}
    assert response.model_dump() == VALID_RESPONSE


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        (httpx.Response(500), "Serwer zgłosił błąd"),
        (httpx.Response(200, text="to nie jest JSON"), "nieznanym formacie"),
        (httpx.Response(200, json={"answer": "bez źródeł"}), "nieznanym formacie"),
    ],
)
def test_bad_response_becomes_readable_error(monkeypatch, response, expected):
    use_backend(monkeypatch, lambda request: response)

    with pytest.raises(BackendError, match=expected):
        send_message("abc123", "Pytanie")


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (httpx.ConnectError("brak połączenia"), "Nie można połączyć"),
        (httpx.ReadTimeout("za długo"), "zbyt długo"),
    ],
)
def test_network_problem_becomes_readable_error(monkeypatch, error, expected):
    def handler(request):
        raise error

    use_backend(monkeypatch, handler)

    with pytest.raises(BackendError, match=expected):
        send_message("abc123", "Pytanie")
