"""Gedeelde testafspraken.

Tests doen nooit echte netwerk-calls naar de PDOK Locatieserver voor de
provincie-lookup: standaard faalt de reverse-call (⇒ provincie onbekend,
fail-closed), en elke test begint en eindigt met een lege lru-cache zodat
gemockte antwoorden nooit tussen tests lekken. Tests die een specifieke
provincie willen, mocken `requests.get` in de provincie-service of
`provincie_blok` in de router zelf opnieuw — dat wint van deze fixture.
"""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.services import provincie as _prov  # noqa: E402


@pytest.fixture(autouse=True)
def _geen_reverse_netwerk(monkeypatch):
    _prov._reverse_cached.cache_clear()

    def _geblokkeerd(*_a, **_k):
        raise RuntimeError("reverse-geocoding is uitgeschakeld in tests")

    monkeypatch.setattr(_prov.requests, "get", _geblokkeerd)
    yield
    _prov._reverse_cached.cache_clear()
