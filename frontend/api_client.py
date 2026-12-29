"""Komunikacja frontendu z backendem: jedyne miejsce, które zna adres i format API."""

import os
from typing import Literal

import httpx
from pydantic import BaseModel, ValidationError

DEFAULT_BACKEND_URL = "http://localhost:8000"
TIMEOUT_SECONDS = 60  # odpowiedź modelu z wyszukiwaniem może trwać kilkadziesiąt sekund


class Source(BaseModel):
    title: str
    url: str
    tax_year: int


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    mode: Literal["general", "pit37"]


class BackendError(Exception):
    """Błąd z komunikatem, który można pokazać użytkownikowi."""


def send_message(session_id: str, message: str) -> ChatResponse:
    """Wysyła wiadomość do `POST /chat` i zwraca sprawdzoną odpowiedź."""
    backend_url = os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL).rstrip("/")
    try:
        response = httpx.post(
            f"{backend_url}/chat",
            json={"session_id": session_id, "message": message},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return ChatResponse.model_validate_json(response.content)
    except httpx.TimeoutException as error:
        raise BackendError("Odpowiedź trwa zbyt długo. Spróbuj ponownie za chwilę.") from error
    except httpx.HTTPStatusError as error:
        raise BackendError("Serwer zgłosił błąd. Spróbuj ponownie za chwilę.") from error
    except httpx.RequestError as error:
        raise BackendError("Nie można połączyć się z serwerem. Sprawdź, czy działa.") from error
    except ValidationError as error:
        raise BackendError("Serwer zwrócił odpowiedź w nieznanym formacie.") from error
