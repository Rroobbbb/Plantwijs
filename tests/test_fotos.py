"""Tests op de fotoverantwoording (content/fotoverantwoording.yaml).

De foto's zelf komen van Wikimedia Commons (scripts/haal_fotos.py); deze tests
bewaken de afspraken: elke foto heeft een entry met maker en een toegestane
licentie, en elke entry wijst naar een bestand dat echt bestaat. Zonder
YAML-bestand slaan de tests over (de fotoronde is dan nog niet gedraaid).
"""

from __future__ import annotations

import os
import sys

import pytest
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO_YAML = os.path.join(BASIS, "content", "fotoverantwoording.yaml")
ASSETS = os.path.join(BASIS, "static", "assets")

# Licenties waarvoor hergebruik met naamsvermelding (of vrijer) is toegestaan.
TOEGESTANE_LICENTIES = ("public domain", "pd", "cc0", "cc by", "cc-by")


def _entries() -> list[dict]:
    if not os.path.exists(FOTO_YAML):
        pytest.skip("content/fotoverantwoording.yaml is er nog niet (fotoronde niet gedraaid)")
    with open(FOTO_YAML, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return [e for e in (raw.get("fotos") or []) if isinstance(e, dict)]


def test_entries_compleet_en_licenties_toegestaan():
    entries = _entries()
    assert entries, "fotoverantwoording.yaml bestaat maar bevat geen fotos"
    for e in entries:
        for veld in ("bestand", "onderwerp", "bron", "maker", "licentie"):
            assert str(e.get(veld) or "").strip(), (e.get("bestand"), f"{veld} ontbreekt")
        licentie = str(e["licentie"]).strip().lower()
        assert licentie.startswith(TOEGESTANE_LICENTIES), (
            e["bestand"], f"licentie niet toegestaan: {e['licentie']}")
        assert "nc" not in licentie.split() and "-nc" not in licentie, (
            e["bestand"], "NC-licentie is niet toegestaan")


def test_elke_entry_wijst_naar_bestaand_bestand():
    for e in _entries():
        pad = os.path.join(ASSETS, str(e["bestand"]).replace("/", os.sep))
        assert os.path.exists(pad), f"entry zonder bestand: {e['bestand']}"


def test_elke_foto_heeft_een_entry():
    entries = {str(e["bestand"]).replace("\\", "/") for e in _entries()}
    for sub in ("soorten", "vormen"):
        map_pad = os.path.join(ASSETS, sub)
        if not os.path.isdir(map_pad):
            continue
        for naam in os.listdir(map_pad):
            if naam.lower().endswith(".jpg"):
                assert f"{sub}/{naam}" in entries, (
                    f"foto zonder verantwoording: {sub}/{naam}")


def test_beeldverantwoording_pagina_bestaat_en_is_schoon():
    _entries()  # skipt zonder YAML
    pagina = os.path.join(BASIS, "static", "beeldverantwoording.html")
    assert os.path.exists(pagina), "static/beeldverantwoording.html ontbreekt"
    with open(pagina, encoding="utf-8") as f:
        inhoud = f.read().lower()
    assert "beeldverantwoording" in inhoud
    assert "subsidie" not in inhoud
