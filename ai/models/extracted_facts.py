from pydantic import BaseModel, Field


class ExtractedFacts(BaseModel):
    """Format odpowiedzi modelu. Nazwy danych muszą być takie same jak w `STEPS`."""

    income: float | None = Field(description="przychód w zł")
    costs: float | None = Field(description="koszty uzyskania przychodu w zł")
    contributions: float | None = Field(description="składki na ubezpieczenia społeczne w zł")
    advances: float | None = Field(description="zaliczki na podatek pobrane przez pracodawcę w zł")
    has_children: bool | None = Field(description="czy chce rozliczyć ulgę na dzieci")
    children_count: int | None = Field(description="liczba dzieci")
    is_question: bool = Field(description="pyta o przepisy lub pojęcia, zamiast podawać dane")
    confirms: bool = Field(description="potwierdza, że dane pokazane przez bota są poprawne")
    wants_exit: bool = Field(description="chce przerwać wypełnianie i wrócić do zwykłych pytań")
