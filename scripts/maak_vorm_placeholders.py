"""Genereer placeholder-illustraties (SVG) per beplantingsvorm.

Eenvoudige, consistente pictogrammen in de huisstijlkleuren voor de
beplantingsplan-maker (static/assets/vormen/<id>.svg). Het zijn bewust
placeholders: zodra er echte (rechtenvrije) foto's zijn, vervangen die de
bestanden 1-op-1 — zelfde pad, zelfde naam, andere extensie mag ook als de
frontend wordt bijgewerkt.

Draaien:  .venv/Scripts/python.exe scripts/maak_vorm_placeholders.py
Idempotent: bestaande bestanden worden overschreven.
"""

from __future__ import annotations

import os

UIT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "static", "assets", "vormen")

ACHTERGROND = "#e9f2ea"
GROND = "#cfe3d2"
DONKER = "#1d5c3f"
LICHT = "#8fd6ae"
WATER = "#9ec8dd"
BLOEM = "#d9a441"

KOP = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120" role="img">'
       f'<rect width="160" height="120" rx="10" fill="{ACHTERGROND}"/>'
       f'<rect y="92" width="160" height="28" rx="10" fill="{GROND}"/>')
STAART = "</svg>"


def boom(x: float, y: float, s: float = 1.0, kleur: str = DONKER) -> str:
    """Eenvoudig boompje: stam + ronde kroon."""
    return (f'<rect x="{x-1.6*s}" y="{y-10*s}" width="{3.2*s}" height="{10*s}" fill="{DONKER}"/>'
            f'<circle cx="{x}" cy="{y-14*s}" r="{7*s}" fill="{kleur}"/>')


def knot(x: float, y: float, s: float = 1.0) -> str:
    """Knotboom: korte dikke stam met bolkop van takjes."""
    uit = (f'<rect x="{x-2.2*s}" y="{y-12*s}" width="{4.4*s}" height="{12*s}" fill="{DONKER}"/>'
           f'<circle cx="{x}" cy="{y-13*s}" r="{4.5*s}" fill="{DONKER}"/>')
    for dx, dy in ((-4, -7), (0, -9), (4, -7), (-2, -8), (2, -8)):
        uit += (f'<line x1="{x}" y1="{y-13*s}" x2="{x+dx*s}" y2="{y-13*s+dy*s}" '
                f'stroke="{LICHT}" stroke-width="{1.6*s}" stroke-linecap="round"/>')
    return uit


def haag(x: float, breedte: float, hoogte: float, golvend: bool) -> str:
    if not golvend:
        return f'<rect x="{x}" y="{92-hoogte}" width="{breedte}" height="{hoogte}" rx="3" fill="{DONKER}"/>'
    bollen = ""
    n = max(3, int(breedte // 14))
    for i in range(n):
        cx = x + (i + 0.5) * breedte / n
        bollen += f'<circle cx="{cx}" cy="{92-hoogte+6}" r="9" fill="{DONKER}"/>'
    bollen += f'<rect x="{x}" y="{92-hoogte+8}" width="{breedte}" height="{hoogte-8}" rx="4" fill="{DONKER}"/>'
    return bollen


def _rij_bomen(aantal: int, s: float = 1.0, wal: bool = False) -> str:
    uit = ""
    if wal:
        uit += f'<path d="M14 92 Q80 72 146 92 Z" fill="{GROND}" stroke="{DONKER}" stroke-width="1.4"/>'
    basis_y = 84 if wal else 92
    for i in range(aantal):
        x = 26 + i * (108 / max(1, aantal - 1))
        uit += boom(x, basis_y, s, LICHT if i % 2 else DONKER)
    return uit


def _vlechtheg() -> str:
    uit = f'<rect x="16" y="66" width="128" height="26" rx="4" fill="none"/>'
    for i in range(7):
        x = 20 + i * 18
        uit += (f'<line x1="{x}" y1="92" x2="{x+16}" y2="66" stroke="{DONKER}" stroke-width="3" stroke-linecap="round"/>'
                f'<line x1="{x+16}" y1="92" x2="{x}" y2="66" stroke="{LICHT}" stroke-width="3" stroke-linecap="round"/>')
    uit += f'<line x1="14" y1="66" x2="146" y2="66" stroke="{DONKER}" stroke-width="3" stroke-linecap="round"/>'
    return uit


def _boomgaard() -> str:
    uit = ""
    for rij, y in ((0, 90), (1, 72)):
        for i in range(4 - rij):
            x = 32 + i * 34 + rij * 17
            s = 1.0 - rij * 0.25
            uit += (f'<rect x="{x-1.4*s}" y="{y-9*s}" width="{2.8*s}" height="{9*s}" fill="{DONKER}"/>'
                    f'<circle cx="{x}" cy="{y-12*s}" r="{6.5*s}" fill="{LICHT}"/>'
                    f'<circle cx="{x+2.5*s}" cy="{y-14*s}" r="{1.6*s}" fill="{BLOEM}"/>')
    return uit


def _griend() -> str:
    uit = ""
    for i in range(10):
        x = 22 + i * 13
        hoogte = 26 + (i % 3) * 6
        uit += (f'<line x1="{x}" y1="92" x2="{x}" y2="{92-hoogte}" stroke="{DONKER}" stroke-width="2.6" stroke-linecap="round"/>'
                f'<line x1="{x}" y1="{92-hoogte+6}" x2="{x-5}" y2="{92-hoogte-4}" stroke="{LICHT}" stroke-width="2" stroke-linecap="round"/>'
                f'<line x1="{x}" y1="{92-hoogte+8}" x2="{x+5}" y2="{92-hoogte-2}" stroke="{LICHT}" stroke-width="2" stroke-linecap="round"/>')
    return uit


def _leiboom() -> str:
    uit = f'<rect x="77" y="52" width="6" height="40" fill="{DONKER}"/>'
    for i, y in enumerate((56, 66, 76)):
        b = 46 - i * 8
        uit += (f'<line x1="{80-b}" y1="{y}" x2="{80+b}" y2="{y}" stroke="{DONKER}" stroke-width="4" stroke-linecap="round"/>'
                f'<rect x="{80-b}" y="{y-7}" width="{2*b}" height="6" rx="3" fill="{LICHT}"/>')
    return uit


def _zoom() -> str:
    uit = haag(96, 50, 34, True)
    for i in range(8):
        x = 18 + i * 10
        uit += f'<line x1="{x}" y1="92" x2="{x+3}" y2="{76-(i%3)*4}" stroke="{DONKER}" stroke-width="1.8" stroke-linecap="round"/>'
        if i % 2:
            uit += f'<circle cx="{x+3}" cy="{73-(i%3)*4}" r="2.6" fill="{BLOEM}"/>'
    return uit


def _graft() -> str:
    uit = (f'<path d="M14 92 L74 92 L74 72 L146 72 L146 120 L14 120 Z" fill="{GROND}" stroke="{DONKER}" stroke-width="1.6"/>')
    uit += haag(60, 28, 24, True)
    return uit


def _poel() -> str:
    return (f'<ellipse cx="80" cy="88" rx="46" ry="16" fill="{WATER}" stroke="{DONKER}" stroke-width="1.6"/>'
            f'<path d="M48 84 Q56 80 64 84" stroke="#ffffff" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="M86 90 Q94 86 102 90" stroke="#ffffff" stroke-width="2" fill="none" stroke-linecap="round"/>'
            + boom(26, 78, 0.8) + boom(136, 76, 0.9, LICHT))


def _oever() -> str:
    return (f'<path d="M14 74 L80 92 L146 92 L146 120 L14 120 Z" fill="{GROND}" stroke="{DONKER}" stroke-width="1.4"/>'
            f'<rect x="80" y="92" width="66" height="14" fill="{WATER}"/>'
            f'<line x1="36" y1="80" x2="36" y2="66" stroke="{DONKER}" stroke-width="2" stroke-linecap="round"/>'
            f'<line x1="52" y1="84" x2="52" y2="72" stroke="{DONKER}" stroke-width="2" stroke-linecap="round"/>'
            f'<line x1="92" y1="92" x2="92" y2="78" stroke="{DONKER}" stroke-width="2" stroke-linecap="round"/>'
            f'<ellipse cx="92" cy="76" rx="2.4" ry="4" fill="{LICHT}"/>')


def _riet() -> str:
    uit = f'<rect x="14" y="96" width="132" height="12" fill="{WATER}"/>'
    for i in range(9):
        x = 26 + i * 14
        hoogte = 34 + (i % 3) * 8
        uit += (f'<line x1="{x}" y1="96" x2="{x}" y2="{96-hoogte}" stroke="{DONKER}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<ellipse cx="{x}" cy="{96-hoogte-4}" rx="2.6" ry="6" fill="{LICHT}"/>')
    return uit


VORMEN: dict[str, str] = {
    "houtwal": _rij_bomen(5, 0.95, wal=True),
    "houtsingel": _rij_bomen(5, 1.0) + haag(18, 124, 16, True),
    "struweelhaag": haag(20, 120, 30, True),
    "knipheg": haag(24, 112, 26, False) + f'<rect x="24" y="60" width="112" height="4" fill="{LICHT}"/>',
    "bomenrij_laan": _rij_bomen(4, 1.1),
    "solitaire_boom": boom(80, 92, 2.4),
    "hoogstamboomgaard": _boomgaard(),
    "geriefbosje": boom(52, 92, 1.4) + boom(80, 92, 1.7, LICHT) + boom(108, 92, 1.3) + boom(66, 92, 1.1, LICHT) + boom(94, 92, 1.2),
    "knotbomen": knot(34, 92, 1.1) + knot(66, 92, 1.0) + knot(98, 92, 1.1) + knot(128, 92, 1.0),
    "griend": _griend(),
    "elzensingel": _rij_bomen(6, 0.75),
    "bloemrijke_zoom": _zoom(),
    "graft": _graft(),
    "houtkade": (f'<path d="M14 92 Q80 76 146 92 Z" fill="{GROND}" stroke="{DONKER}" stroke-width="1.4"/>'
                 f'<rect x="14" y="96" width="132" height="10" fill="{WATER}"/>'
                 + boom(45, 84, 0.9) + boom(80, 82, 1.0, LICHT) + boom(115, 84, 0.9)),
    "vlechtheg": _vlechtheg(),
    "natuurvriendelijke_oever": _oever(),
    "poel": _poel(),
    "rietzoom": _riet(),
    "boomgroep": boom(58, 92, 1.5) + boom(84, 92, 1.9, LICHT) + boom(108, 92, 1.4),
    "leiboom": _leiboom(),
}


def main() -> None:
    os.makedirs(UIT_DIR, exist_ok=True)
    for vid, tekening in VORMEN.items():
        pad = os.path.join(UIT_DIR, f"{vid}.svg")
        with open(pad, "w", encoding="utf-8") as f:
            f.write(KOP + tekening + STAART)
        print("geschreven:", pad)


if __name__ == "__main__":
    main()
