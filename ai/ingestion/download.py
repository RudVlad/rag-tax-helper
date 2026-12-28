"""Pobiera oficjalne źródła do `data/sources/` i zapisuje ich metadane.

Uruchomienie: python -m ai.ingestion.download
"""

import hashlib
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SOURCES_DIR = Path(__file__).resolve().parents[2] / "data" / "sources"
METADATA_FILE = SOURCES_DIR / "metadata.json"

# Subdomena "www." też jest dozwolona, inne subdomeny nie.
ALLOWED_DOMAINS = {"api.sejm.gov.pl", "isap.sejm.gov.pl", "podatki.gov.pl", "gov.pl"}

SOURCES = [
    {
        "source_id": "ustawa-pit",
        "file": "ustawa-pit.pdf",
        "title": "Ustawa z dnia 26 lipca 1991 r. o podatku dochodowym od osób fizycznych",
        "url": "https://api.sejm.gov.pl/eli/acts/DU/1991/350/text/U/D19910350Lj.pdf",
        "tax_year": 2026,
    },
    {
        "source_id": "broszura-pit-37",
        "file": "broszura-pit-37-2025.pdf",
        "title": "Broszura informacyjna do PIT-37 za 2025 r.",
        "url": "https://www.podatki.gov.pl/media/zzfhmt2c/broszura-pit-37-za-2025-r.pdf",
        "tax_year": 2025,
    },
]


def check_url(url: str) -> None:
    """Zgłasza błąd, jeśli adres nie jest adresem HTTPS w dozwolonej domenie."""
    parts = urlsplit(url)
    domain = (parts.hostname or "").removeprefix("www.")
    if parts.scheme != "https" or domain not in ALLOWED_DOMAINS:
        raise ValueError(f"Niedozwolony adres źródła: {url}")


class CheckedRedirects(urllib.request.HTTPRedirectHandler):
    """Sprawdza adres przekierowania, zanim program się z nim połączy."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url: str) -> tuple[bytes, str]:
    """Zwraca treść pliku PDF i adres, spod którego naprawdę przyszła."""
    check_url(url)
    opener = urllib.request.build_opener(CheckedRedirects)
    with opener.open(url, timeout=60) as response:
        content = response.read()
        final_url = response.url
    if not content.startswith(b"%PDF-"):
        raise ValueError(f"To nie jest plik PDF: {url}")
    return content, final_url


def main() -> None:
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    metadata = []
    for source in SOURCES:
        content, final_url = download(source["url"])
        (SOURCES_DIR / source["file"]).write_bytes(content)
        metadata.append(
            source
            | {
                "url": final_url,
                "download_date": date.today().isoformat(),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
        )
        print(f"{source['file']}: {len(content)} bajtów z {final_url}")
    text = json.dumps(metadata, ensure_ascii=False, indent=2)
    METADATA_FILE.write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
