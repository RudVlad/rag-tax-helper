from pydantic import BaseModel


class Source(BaseModel):
    title: str
    url: str
    tax_year: int
