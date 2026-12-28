"""Buduje `data/fragments.jsonl` z plików pobranych do `data/sources/`.

Uruchomienie: python -m ai.ingestion.build_fragments
Potrwa około minuty, bo ustawa ma ponad 400 stron.
"""

import json
import re
import sys

from ai.ingestion.download import METADATA_FILE, SOURCES_DIR
from ai.ingestion.pdf_text import Line, read_brochure, read_law
from ai.ingestion.split import Chunk, split_brochure, split_law

FRAGMENTS_FILE = SOURCES_DIR.parent / "fragments.jsonl"


def lost_articles(lines: list[Line], chunks: list[Chunk], skipped: list[str]) -> set[str]:
    """Zwraca artykuły, które są w tekście ustawy, a nie ma ich ani w wyniku, ani w pominiętych."""
    # Wzorzec jest celowo inny i szerszy niż w split.py, żeby wykryć numer, którego tamten nie zna.
    pattern = re.compile(r"[\[<\s]*Art\. ([^\s.]+)")
    in_text = {match.group(1) for line in lines if (match := pattern.match(line.text))}
    labels = [chunk.article for chunk in chunks] + skipped
    return in_text - {label.split()[1] for label in labels}


def main() -> None:
    sources = {
        source["source_id"]: source
        for source in json.loads(METADATA_FILE.read_text(encoding="utf-8"))
    }

    law = sources["ustawa-pit"]
    lines, change_dates = read_law(SOURCES_DIR / law["file"])
    law_chunks, repealed = split_law(lines, change_dates, law)
    if lost := lost_articles(lines, law_chunks, repealed):
        raise ValueError(f"Zgubione artykuły: {sorted(lost)}")

    brochure = sources["broszura-pit-37"]
    brochure_chunks, empty = split_brochure(
        *read_brochure(SOURCES_DIR / brochure["file"]), brochure
    )

    chunks = law_chunks + brochure_chunks
    if len({chunk.doc_id for chunk in chunks}) != len(chunks):
        raise ValueError("Powtórzone doc_id")
    with FRAGMENTS_FILE.open("w", encoding="utf-8", newline="\n") as file:
        for chunk in chunks:
            file.write(chunk.model_dump_json() + "\n")

    print(f"Ustawa: {len(law_chunks)} fragmentów, pominięte bez treści: {len(repealed)}")
    print(f"Broszura: {len(brochure_chunks)} fragmentów, nagłówki bez tekstu: {len(empty)}")
    print(f"Zapisano {FRAGMENTS_FILE}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
