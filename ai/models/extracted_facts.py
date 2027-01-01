from pydantic import BaseModel, Field


class ExtractedFacts(BaseModel):
    """Format odpowiedzi modelu. Nazwy danych muszą być takie same jak w `STEPS`."""

    income: float | None = Field(description="przychód w zł")
    costs: float | None = Field(description="koszty uzyskania przychodu w zł")
    contributions: float | None = Field(description="składki na ubezpieczenia społeczne w zł")
    advances: float | None = Field(description="zaliczki na podatek pobrane przez pracodawcę w zł")
    has_children: bool | None = Field(description="czy chce rozliczyć ulgę na dzieci")
    children_count: int | None = Field(description="liczba dzieci")
    needs_help: bool = Field(
        description="nie rozumie ostatniego pytania bota albo pyta, co wpisać lub gdzie to znaleźć"
    )
    is_question: bool = Field(
        description="pyta o przepisy, terminy lub ulgi, a nie o znaczenie ostatniego pytania bota"
    )
    confirms: bool = Field(description="potwierdza, że dane pokazane przez bota są poprawne")
    wants_exit: bool = Field(description="chce przerwać wypełnianie i wrócić do zwykłych pytań")
