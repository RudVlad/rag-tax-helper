import urllib.request

import pytest

from ai.ingestion.download import SOURCES, CheckedRedirects, check_url


@pytest.mark.parametrize("url", [source["url"] for source in SOURCES])
def test_configured_sources_are_allowed(url):
    check_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://podatki.gov.pl/plik.pdf",
        "https://example.com/plik.pdf",
        "https://podatki.gov.pl.example.com/plik.pdf",
        "https://example.com/podatki.gov.pl",
        "https://podatki.gov.pl@example.com/plik.pdf",
        "file:///C:/plik.pdf",
    ],
)
def test_other_addresses_are_rejected(url):
    with pytest.raises(ValueError, match="Niedozwolony adres"):
        check_url(url)


def test_redirect_to_other_domain_is_rejected():
    request = urllib.request.Request("https://podatki.gov.pl/plik.pdf")

    with pytest.raises(ValueError, match="Niedozwolony adres"):
        CheckedRedirects().redirect_request(
            request, None, 302, "Found", {}, "https://example.com/plik.pdf"
        )
