"""Dzieli linie tekstu na fragmenty z metadanymi. Nie czyta plików ani sieci."""

import re
from datetime import date

from pydantic import BaseModel

from ai.ingestion.pdf_text import Line

MAX_LENGTH = 2000  # dłuższy ustęp dzielimy na punkty
LEFT_EDGE = 60  # od lewej krawędzi zaczynają się punkty i ich część wspólna, reszta ma wcięcie

# [^\W\d_] to dowolna litera, także polska: są "art. 22ł" i "ust. 1ł".
ARTICLE = re.compile(r"Art\. (\d+[^\W\d_]*(?:–\d+[^\W\d_]*)?)\. ?")
PARAGRAPH = re.compile(r"(\d+[^\W\d_]*)\. ")
POINT = re.compile(r"(\d+[^\W\d_]*)\) ")
CHAPTER = re.compile(r"(Rozdział|Oddział) \d")
SPLIT_WORD = re.compile(r"(^|[ („])[^\W\d_][a-ząćęłńóśźż]*-$")
LIST_ITEM = re.compile(r"\d+[^\W\d_]*\) |[a-z]{1,2}\) |[–•|] ")
NO_CONTENT = re.compile(r"(\S+[.)] )?\((uchylon[ya]|pominięt[ye]|utracił moc)\)[;,.]?")
FOOTNOTE_MARK = re.compile(r"(?<=[a-zł.)])[1-9]\d?\)(?=[);, ]|$)")  # "z późn. zm.17))"
FOOTNOTE = re.compile(r"\[(\d+)\] ?")
SECTION = re.compile(r"(\d+(?:\.\d+)*)\. (.+)")


class Chunk(BaseModel):
    """Pola modelu `Fragment` bez `score`, bo wynik powstaje dopiero podczas wyszukiwania."""

    doc_id: str
    text: str
    title: str
    url: str
    article: str | None
    tax_year: int


def join_lines(lines: list[Line]) -> str:
    """Skleja linie w tekst. Nowa linia zostaje przed elementem listy, tabelą i tekstem po nich."""
    text = lines[0].text
    for previous, line in zip(lines, lines[1:], strict=False):
        last_line = text.splitlines()[-1]
        after_table = last_line.startswith("| ")
        after_list = LIST_ITEM.match(last_line) and line.x < previous.x - 5  # koniec wcięcia
        if LIST_ITEM.match(line.text) or after_table or after_list:
            text += "\n" + line.text
        elif line.text.startswith("-"):
            text += line.text[1:]  # "celno-" i "-skarbowej": łącznik jest częścią słowa
        elif SPLIT_WORD.search(text):
            text = text[:-1] + line.text  # "okreś-" i "lonych": łącznik tylko dzieli słowo
        elif re.search(r"\w-$", text):
            text += line.text  # "PIT-" i "36" albo podzielony adres strony
        else:
            text += " " + line.text
    return text


def apply_changes(lines: list[Line], change_dates: dict[int, date], as_of: date) -> list[Line]:
    """Zostawia brzmienie przepisów z dnia `as_of`.

    W PDF [tekst] to brzmienie przed zmianą, a <tekst> po zmianie. Datę zmiany podaje margines.
    """
    result = []
    opened = ""  # "[" albo "<", gdy jesteśmy w środku zmiany, która może mieć wiele linii
    changed = False
    for line in lines:
        kept = ""
        # Liczba w nawiasie, np. "art. 9[2]", to numer artykułu, a nie zmiana.
        for part in re.split(r"(\[\d+\]|[\[\]<>])", line.text):
            if part in ("[", "<"):
                # Notatka bywa stronę wcześniej, przy początku zmienianego ustępu.
                change = change_dates.get(line.page) or change_dates.get(line.page - 1)
                if change is None:
                    raise ValueError(f"Zmiana bez daty na stronie {line.page}: {line.text}")
                opened = part
                changed = change <= as_of
            elif part in ("]", ">"):
                opened = ""
            elif not opened or (opened == "<") == changed:
                kept += part
        kept = " ".join(kept.split())
        if kept:
            result.append(line._replace(text=kept))
    return result


def drop_chapter_headings(lines: list[Line]) -> list[Line]:
    """Usuwa nagłówki rozdziałów i oddziałów razem z ich tytułami."""
    result = []
    in_heading = True  # przed art. 1 jest tytuł ustawy
    for line in lines:
        if CHAPTER.match(line.text):
            in_heading = True
        elif ARTICLE.match(line.text):
            in_heading = False
        if not in_heading:
            result.append(line)
    return result


def split_at(lines: list[Line], pattern: re.Pattern) -> tuple[list[Line], dict[str, list[Line]]]:
    """Dzieli linie w miejscach pasujących do wzorca. Zwraca wstęp i części według numerów."""
    intro: list[Line] = []
    parts: dict[str, list[Line]] = {}
    current = intro
    for line in lines:
        if match := pattern.match(line.text):
            number = match.group(1)
            if number in parts:
                raise ValueError(f"Powtórzony numer {number} na stronie {line.page}: {line.text}")
            current = parts[number] = []
        current.append(line)
    return intro, parts


def split_points(lines: list[Line]) -> dict[str, list[Line]]:
    """Dzieli długi przepis na punkty. Każdy dostaje wstęp i część wspólną z końca przepisu."""
    intro, points = split_at(lines, POINT)
    if not points:
        return {}
    last = list(points)[-1]
    ending: list[Line] = []
    for index, line in enumerate(points[last]):
        if line.text.startswith("– ") and line.x < LEFT_EDGE:
            points[last], ending = points[last][:index], points[last][index:]
            break
    return {number: intro + point + ending for number, point in points.items()}


def split_law(
    lines: list[Line], change_dates: dict[int, date], source: dict
) -> tuple[list[Chunk], list[str]]:
    """Zwraca fragmenty ustawy i listę pominiętych przepisów bez treści, np. uchylonych."""
    chunks: list[Chunk] = []
    skipped: list[str] = []

    def add(numbers: dict[str, str], part: list[Line], page: int) -> None:
        label = " ".join(f"{name} {number}" for name, number in numbers.items())
        # "art. 27 ust. 1" -> "art-27-ust-1"
        slug = label.replace(". ", "-").replace(" ", "-")
        chunks.append(
            Chunk(
                doc_id=f"{source['source_id']}-{slug}",
                text=FOOTNOTE_MARK.sub("", join_lines(part)),
                title=source["title"],
                url=f"{source['url']}#page={page}",
                article=label,
                tax_year=source["tax_year"],
            )
        )

    lines = apply_changes(lines, change_dates, as_of=date(source["tax_year"], 12, 31))
    _, articles = split_at(drop_chapter_headings(lines), ARTICLE)
    for article, article_lines in articles.items():
        first = article_lines[0]
        body = [first._replace(text=ARTICLE.sub("", first.text, count=1)), *article_lines[1:]]
        intro, paragraphs = split_at(body, PARAGRAPH)
        if intro:  # artykuł bez ustępów
            if paragraphs:
                raise ValueError(f"Tekst przed pierwszym ustępem w art. {article}")
            paragraphs = {"": intro}
        for paragraph, part in paragraphs.items():
            numbers = {"art.": article}
            if paragraph:
                numbers["ust."] = paragraph
            text = join_lines(part)
            points = split_points(part) if len(text) > MAX_LENGTH else {}
            if NO_CONTENT.fullmatch(text):
                skipped.append(" ".join(f"{name} {number}" for name, number in numbers.items()))
            elif not points:
                add(numbers, part, part[0].page)
            for point, point_lines in points.items():
                own_line = next(line for line in point_lines if line.text.startswith(f"{point}) "))
                point_numbers = numbers | {"pkt": point}
                if NO_CONTENT.fullmatch(own_line.text):
                    skipped.append(" ".join(f"{n} {number}" for n, number in point_numbers.items()))
                else:
                    add(point_numbers, point_lines, own_line.page)
    return chunks, skipped


def read_contents(lines: list[Line]) -> tuple[dict[str, str], list[Line]]:
    """Oddziela spis treści (numer i tytuł rozdziału) od właściwego tekstu broszury."""
    contents: dict[str, str] = {}
    number = ""
    end = len(lines)
    for index, line in enumerate(lines):
        match = SECTION.match(line.text)
        if match and match.group(1) == "1" and contents:
            end = index
            break  # rozdział 1 drugi raz, czyli koniec spisu treści
        text = line.text
        if match:
            number, text = match.groups()
        if number:
            text = re.sub(r"\s*\.{3,}.*", "", text)  # kropki i numer strony
            contents[number] = f"{contents.get(number, '')} {text}".strip()
    return contents, lines[end:]


def read_footnotes(lines: list[Line]) -> dict[str, str]:
    """Zwraca przypisy broszury: numer i treść."""
    _, parts = split_at(lines, FOOTNOTE)
    footnotes = {}
    for number, part in parts.items():
        text = FOOTNOTE.sub("", join_lines(part), count=1)
        text = re.sub(r" ?\(\[\d+\]\)", "", text)  # indeks z numerem wersji: "PIT-11(29)"
        footnotes[number] = text.replace(" ,", ",").strip()
    return footnotes


def split_brochure(
    lines: list[Line], footnote_lines: list[Line], source: dict
) -> tuple[list[Chunk], list[str]]:
    """Zwraca rozdziały broszury i listę nagłówków, pod którymi nie ma własnego tekstu."""
    contents, lines = read_contents(lines)
    footnotes = read_footnotes(footnote_lines)
    waiting = list(contents)  # nagłówki muszą wystąpić w kolejności ze spisu treści
    sections: dict[str, list[Line]] = {}
    current: list[Line] = []
    for line in lines:
        if waiting and line.text.startswith(f"{waiting[0]}. "):
            current = sections[waiting.pop(0)] = []
        current.append(line)
    if waiting:
        raise ValueError(f"Nie znaleziono rozdziałów broszury: {waiting}")

    chunks: list[Chunk] = []
    skipped: list[str] = []
    for number, section in sections.items():
        text = join_lines(section)
        heading = f"{number}. {contents[number]}"
        if len(re.sub(r"\[\d+\]", "", text)) <= len(heading):
            skipped.append(heading)
            continue
        text = re.sub(rf"^({re.escape(heading)}(\[\d+\])?) ", r"\1\n", text)
        # "Warunki" nic nie mówi bez nagłówków nadrzędnych, więc dopisujemy je na początku.
        levels = number.split(".")
        parents = [".".join(levels[:depth]) for depth in range(1, len(levels))]
        for parent in reversed(parents):
            text = f"{parent}. {contents[parent]}\n{text}"
        for mark in dict.fromkeys(re.findall(r"\[(\d+)\]", text)):
            text += f"\nPrzypis {mark}: {footnotes[mark]}"
        chunks.append(
            Chunk(
                doc_id=f"{source['source_id']}-{source['tax_year']}-{number.replace('.', '-')}",
                text=text,
                title=f"{source['title']}, rozdział {number}",
                url=f"{source['url']}#page={section[0].page}",
                article=None,
                tax_year=source["tax_year"],
            )
        )
    return chunks, skipped
