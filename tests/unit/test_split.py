from datetime import date

import pytest

from ai.ingestion.pdf_text import Line, change_date, table_rows
from ai.ingestion.split import (
    Chunk,
    apply_changes,
    join_lines,
    split_brochure,
    split_law,
)
from ai.rag.retrieval import Fragment

LAW = {
    "source_id": "ustawa-pit",
    "title": "Ustawa o PIT",
    "url": "https://example.invalid/ustawa.pdf",
    "tax_year": 2026,
}
BROCHURE = {
    "source_id": "broszura-pit-37",
    "title": "Broszura do PIT-37",
    "url": "https://example.invalid/broszura.pdf",
    "tax_year": 2025,
}


def make_lines(text: str, page: int = 1, x: float = 82) -> list[Line]:
    return [Line(page, x, line) for line in text.strip().splitlines()]


def law_chunks(text: str) -> dict[str, Chunk]:
    chunks, _ = split_law(make_lines(text), {}, LAW)
    return {chunk.doc_id: chunk for chunk in chunks}


def test_chunk_has_all_fragment_fields_except_score():
    assert set(Chunk.model_fields) == set(Fragment.model_fields) - {"score"}


def test_law_is_split_into_articles_and_paragraphs():
    lines = make_lines("Rozdział 1\nPrzepisy ogólne\nArt. 1. Ustawa reguluje\npodatek.", page=1)
    lines += make_lines(
        "Rozdział 2\nPodatek\nArt. 22ł. 1. Pierwszy.\n1a. Drugi, art. 5\nust. 2.", 7
    )

    chunks, skipped = split_law(lines, {}, LAW)

    assert [(chunk.doc_id, chunk.article, chunk.text) for chunk in chunks] == [
        ("ustawa-pit-art-1", "art. 1", "Ustawa reguluje podatek."),
        ("ustawa-pit-art-22ł-ust-1", "art. 22ł ust. 1", "1. Pierwszy."),
        ("ustawa-pit-art-22ł-ust-1a", "art. 22ł ust. 1a", "1a. Drugi, art. 5 ust. 2."),
    ]
    assert chunks[1].url == "https://example.invalid/ustawa.pdf#page=7"
    assert chunks[1].tax_year == 2026
    assert skipped == []


def test_repealed_provisions_are_skipped_but_reported():
    text = "Art. 1. (uchylony)\nArt. 2. 1. Treść.\n2. (uchylony)\nArt. 46–51. (pominięte)"

    chunks, skipped = split_law(make_lines(text), {}, LAW)

    assert [chunk.article for chunk in chunks] == ["art. 2 ust. 1"]
    assert skipped == ["art. 1", "art. 2 ust. 2", "art. 46–51"]


def test_long_paragraph_is_split_into_points_with_intro_and_ending():
    lines = make_lines("Art. 21. 1. Wolne od podatku są:")
    lines += make_lines(f"1) renty {'x' * 2000};\n2) (uchylony)\n3) nagrody", x=57)
    lines += make_lines("– do 100 zł.", x=57)

    chunks, skipped = split_law(lines, {}, LAW)

    assert [chunk.doc_id for chunk in chunks] == [
        "ustawa-pit-art-21-ust-1-pkt-1",
        "ustawa-pit-art-21-ust-1-pkt-3",
    ]
    assert chunks[1].text == "1. Wolne od podatku są:\n3) nagrody\n– do 100 zł."
    assert skipped == ["art. 21 ust. 1 pkt 2"]


def test_short_paragraph_keeps_its_points_together():
    chunks = law_chunks("Art. 5. 1. Źródłami są:\n1) praca,\n2) najem.")

    assert chunks["ustawa-pit-art-5-ust-1"].text == "1. Źródłami są:\n1) praca,\n2) najem."


def test_repeated_paragraph_number_is_an_error():
    with pytest.raises(ValueError, match="Powtórzony numer 1"):
        law_chunks("Art. 5. 1. Pierwszy.\n1. Znowu pierwszy.")


def test_footnote_number_is_removed_from_law():
    chunks = law_chunks(
        "Art. 5. Kwota 8700 zł11); ustawa (Dz. U. poz. 1, z późn. zm.17)) i pkt 2)."
    )

    assert chunks["ustawa-pit-art-5"].text == (
        "Kwota 8700 zł; ustawa (Dz. U. poz. 1, z późn. zm.) i pkt 2)."
    )


@pytest.mark.parametrize(
    ("starts", "expected"),
    [
        (date(2026, 10, 1), "Limit nowy, dwie linie, art. 9[2]."),
        (date(2026, 12, 31), "Limit nowy, dwie linie, art. 9[2]."),
        (date(2027, 1, 1), "Limit stary, art. 9[2]."),
    ],
)
def test_only_wording_valid_on_given_day_is_kept(starts, expected):
    lines = make_lines("Limit [stary,] <nowy,\ndwie linie,> art. 9[2].", page=5)

    result = apply_changes(lines, {5: starts}, as_of=date(2026, 12, 31))

    assert join_lines(result) == expected


def test_change_can_use_date_from_previous_page_only():
    lines = make_lines("[stary] <nowy>", page=5)

    assert apply_changes(lines, {4: date(2026, 7, 1)}, date(2026, 12, 31))[0].text == "nowy"
    with pytest.raises(ValueError, match="Zmiana bez daty na stronie 5"):
        apply_changes(lines, {3: date(2026, 7, 1)}, date(2026, 12, 31))


def test_change_date_is_read_from_margin():
    assert change_date("Zmiana w ust. 3d\nwejdzie w życie z\ndn. 1.01.2027 r. (Dz.") == date(
        2027, 1, 1
    )
    assert change_date("Opracowano na podstawie: t.j.") is None
    with pytest.raises(ValueError, match="Kilka dat"):
        change_date("z dn. 1.01.2027 r. oraz z dn. 1.01.2028 r.")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("kwoty okreś-\nlonych", "kwoty określonych"),
        ("kontroli celno-\n-skarbowej", "kontroli celno-skarbowej"),
        ("zeznanie PIT-\n36", "zeznanie PIT-36"),
        ("https://podatki.gov.pl/e-\nwizyta", "https://podatki.gov.pl/e-wizyta"),
    ],
)
def test_hyphen_at_line_end(text, expected):
    assert join_lines(make_lines(text)) == expected


def test_text_after_list_starts_in_new_line():
    lines = [Line(1, 99, "• praca,"), Line(1, 99, "• najem"), Line(1, 120, "domu.")]
    lines.append(Line(1, 71, "Dalszy tekst."))

    assert join_lines(lines) == "• praca,\n• najem domu.\nDalszy tekst."


def test_merged_table_cells_are_filled():
    rows = [["Podstawa\nw zł", None, "Podatek"], ["ponad", "do", None], ["", "120 000", "12 %"]]

    assert table_rows(rows) == [
        "| Podstawa w zł | Podstawa w zł | Podatek |",
        "| ponad | do | Podatek |",
        "| – | 120 000 | 12 % |",
    ]


def test_brochure_is_split_by_headings_from_contents():
    lines = make_lines(
        """
Spis treści
1. Zeznanie ........ 2
1.1. Kto składa bardzo długi
tytuł ........ 2
2. Termin ........ 3
1. Zeznanie
1.1. Kto składa bardzo długi
tytuł
Składa podatnik z PIT-11[4], poz.
36. To nie jest nagłówek.
2. Termin
Do 30 kwietnia.
"""
    )
    footnotes = make_lines("[4] Wariant\n29.")

    chunks, empty = split_brochure(lines, footnotes, BROCHURE)

    assert [chunk.doc_id for chunk in chunks] == [
        "broszura-pit-37-2025-1-1",
        "broszura-pit-37-2025-2",
    ]
    assert chunks[0].text == (
        "1. Zeznanie\n1.1. Kto składa bardzo długi tytuł\n"
        "Składa podatnik z PIT-11[4], poz. 36. To nie jest nagłówek.\nPrzypis 4: Wariant 29."
    )
    assert chunks[0].title == "Broszura do PIT-37, rozdział 1.1"
    assert chunks[0].article is None
    assert chunks[0].tax_year == 2025
    assert empty == ["1. Zeznanie"]


def test_missing_brochure_heading_is_an_error():
    lines = make_lines("1. Zeznanie .... 2\n2. Termin .... 3\n1. Zeznanie\nTekst.")

    with pytest.raises(ValueError, match="Nie znaleziono rozdziałów"):
        split_brochure(lines, [], BROCHURE)
