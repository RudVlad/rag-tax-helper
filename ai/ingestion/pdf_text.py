"""Wyciąga z plików PDF linie tekstu razem z numerem strony.

Progi położenia i wielkości czcionki są dobrane do układu tych dwóch dokumentów.
Po pobraniu nowej wersji pliku trzeba je sprawdzić ponownie.
"""

import re
from datetime import date
from pathlib import Path
from typing import NamedTuple

import pdfplumber

LAW_MARGIN_X = 472  # dalej na prawo są już tylko notatki o zmianach
SMALL_FONT = 8.5  # mniejsze są tylko indeksy i numery przypisów


class Line(NamedTuple):
    page: int
    x: float  # odległość od lewej krawędzi strony, pokazuje wcięcie
    text: str


def table_rows(rows: list[list[str | None]]) -> list[str]:
    """Zamienia tabelę na wiersze "| a | b |".

    None oznacza komórkę scaloną: w pierwszym wierszu z komórką po lewej, dalej z komórką wyżej.
    """
    result = []
    above: list[str] = []
    for row in rows:
        cells: list[str] = []
        for column, cell in enumerate(row):
            if cell is None:
                cell = above[column] if above else cells[-1]
            cells.append(" ".join(cell.split()) or "–")
        result.append("| " + " | ".join(cells) + " |")
        above = cells
    return result


def page_lines(page, text_page) -> list[Line]:
    """Zwraca linie z `text_page`, a tabele z całej strony `page` jako osobne wiersze."""
    # Ramki wokół zwykłego tekstu pdfplumber też uznaje za tabele, ale mają mniej niż 3 kolumny.
    tables = [table for table in page.find_tables() if len(table.extract()[0]) >= 3]
    found = []
    for line in text_page.extract_text_lines(return_chars=False):
        if not any(table.bbox[1] <= line["top"] <= table.bbox[3] for table in tables):
            found.append((line["top"], line["x0"], line["text"]))
    for table in tables:
        for text in table_rows(table.extract()):
            found.append((table.bbox[1], table.bbox[0], text))
    found.sort(key=lambda item: item[0])  # sortowanie zachowuje kolejność wierszy tabeli
    return [Line(page.page_number, x, text) for _, x, text in found]


def align_subscripts(chars: list[dict]) -> None:
    """Przesuwa indeks z "CO2" na wysokość liter. Inaczej "2" trafia na koniec linii."""
    for previous, char in zip(chars, chars[1:], strict=False):
        # Spacja po indeksie też jest mała.
        if char["size"] < SMALL_FONT and previous["text"] + char["text"] in ("O2", "2 "):
            for key in ("top", "bottom", "doctop"):
                char[key] = previous[key]


def change_date(margin_text: str) -> date | None:
    """Odczytuje z notatki na marginesie datę, od której działa zmiana przepisu."""
    dates = set(re.findall(r"dn\.\s+(\d{1,2})\.(\d{2})\.(\d{4})", margin_text))
    if len(dates) > 1:
        raise ValueError(f"Kilka dat zmian na jednej stronie: {margin_text}")
    if not dates:
        return None
    day, month, year = dates.pop()
    return date(int(year), int(month), int(day))


def read_law(path: Path) -> tuple[list[Line], dict[int, date]]:
    """Zwraca linie ustawy bez załączników oraz daty zmian dla stron, które je zapowiadają."""
    lines: list[Line] = []
    change_dates: dict[int, date] = {}

    def is_main_text(obj: dict) -> bool:
        # Pomija nagłówek, datę na dole, margines i przypisy (czcionka 10 z numerem 6,5).
        return (
            obj["object_type"] == "char"
            and obj["x0"] < LAW_MARGIN_X
            and 60 < obj["top"] < 775
            and (obj["size"] > 11 or 7 < obj["size"] < SMALL_FONT)
        )

    def is_margin(obj: dict) -> bool:
        return obj["object_type"] == "char" and obj["x0"] >= LAW_MARGIN_X

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            align_subscripts(page.chars)
            for line in page_lines(page, page.filter(is_main_text)):
                if line.text.startswith("Załączniki do ustawy"):
                    return lines, change_dates
                lines.append(line)
            changed = change_date(page.filter(is_margin).extract_text())
            if changed:
                change_dates[page.page_number] = changed
            page.close()  # zwalnia pamięć, bo ustawa ma ponad 400 stron
    raise ValueError("Nie znaleziono początku załączników do ustawy")


def read_brochure(path: Path) -> tuple[list[Line], list[Line]]:
    """Zwraca osobno linie tekstu broszury i linie przypisów z dołu stron."""
    lines: list[Line] = []
    footnote_lines: list[Line] = []

    def is_main_text(obj: dict) -> bool:
        # Pomija nagłówek i numer strony. Numery przypisów w tekście mają czcionkę 8.
        return (
            obj["object_type"] == "char"
            and 90 < obj["top"] < 765
            and (obj["size"] > 10.5 or 7 < obj["size"] < SMALL_FONT)
        )

    def is_footnote(obj: dict) -> bool:
        # Treść przypisu ma czcionkę 9-10, a numer przed nią 6,5.
        return (
            obj["object_type"] == "char"
            and 90 < obj["top"] < 765
            and (SMALL_FONT < obj["size"] < 10.5 or obj["size"] < 7)
        )

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            # Mały numer przypisu zapisujemy w nawiasie. Inaczej "PIT-11" z przypisem 4
            # zamienia się w "PIT-114".
            for char in page.chars:
                if char["size"] < SMALL_FONT and char["text"].isdigit():
                    char["text"] = f"[{char['text']}]"
            for line in page_lines(page, page.filter(is_main_text)):
                lines.append(line._replace(text=line.text.replace("][", "")))
            for line in page.filter(is_footnote).extract_text_lines(return_chars=False):
                text = line["text"].replace("][", "")
                footnote_lines.append(Line(page.page_number, line["x0"], text))
    return lines, footnote_lines
