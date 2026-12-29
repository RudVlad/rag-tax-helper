from typing import Literal

from pydantic import BaseModel

from backend.models.source import Source


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    mode: Literal["general", "pit37"]
