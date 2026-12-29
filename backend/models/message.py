from pydantic import BaseModel


class Message(BaseModel):
    """Wiadomość w czacie."""

    session_id: str
    message: str
