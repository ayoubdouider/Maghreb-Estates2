#!/usr/bin/env python3
"""Definitieve LinkedIn-infographic (basis: variante C), 1080x1350, bewerkbare SVG.

Geoptimaliseerd voor weergave op 350-400 px breed (schaal ~0,33): alle inhoud
>= 24 px, jaartallen en bedragen >= 32 px. Cijfers geverifieerd tegen
Office des Changes, IMEE octobre 2026 (p. 2 grafiek « Janvier- octobre », p. 5 tabel).
"""
import os
import sys

import gen
from gen import (Doc, measure, col_path, W, NB, YEARS, MDH, LABELS,
                 SERIF, SANS, GREEN, GREEN_MID, CREAM, BORDER, MUTED, ACCENT)

TITLE_1 = "Les transferts des MRE"
TITLE_2 = "bondissent en 2026."
SUBTITLE = "Évolution des transferts de fonds de janvier à octobre."
KICKER = "JANVIER À OCTOBRE 2026"
GROWTH = f"+13,2{NB}%"
NOTE_1 = "Les transferts des MRE ne correspondent pas exclusivement"
NOTE_2 = "à des investissements immobiliers."
SOURCE = f"Source{NB}: Office des Changes, octobre 2026. Données provisoires."

DESC = ("Les transferts des MRE bondissent en 2026. Transferts de fonds des Marocains "
        "résidant à l'étranger, cumul de janvier à octobre, en milliards de dirhams : 2022 : 90,9 ; "
        "2023 : 96,5 ; 2024 : 101,4 ; 2025 : 103,2 ; 2026 : 116,8. +13,2 % par rapport à janvier–octobre 2025, "
        "+25,9 milliards de dirhams par rapport à 2022. Source : Office des Changes, octobre 2026. "
        "Données provisoires.")

# 2022-2025: lichte tint van het merkgroen (salie). Contrast 3,4:1 op crème (>= 3:1),
# kleurenblind-scheiding met terracotta ΔE 8,7 (gevalideerd). Alternatief: GREEN_MID (#34522e).
BAR = "#7d8f78"


LOGO_SVG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-creme.svg")
# Geometrische omtrek van het logo in het Canva-bestand (3000 x 750 pt), gemeten in Chromium.
LOGO_BBOX = (855.4417, 229.5, 1288.2043, 335.6125)   # x, y, breedte, hoogte


def logo_group(d, cx, cy, height, fill, gid="logo"):
    """Officieel hoofdlogo (Canva-export, wit achtergrondvlak verwijderd) als inline vectorpaden."""
    import re
    s = open(LOGO_SVG, encoding="utf-8").read()
    glyphs = dict(re.findall(r'<g id="(glyph-[^"]+)">\s*<path d="([^"]+)"', s))
    uses = re.findall(r'<use xlink:href="#(glyph-[^"]+)" x="([\d.\-]+)" y="([\d.\-]+)"/>', s)
    bx, by, bw, bh = LOGO_BBOX
    k = height / bh
    tx, ty = cx - bw * k / 2 - bx * k, cy - height / 2 - by * k
    d.add(f'<g id="{gid}" data-name="Logo Maghreb Estates" fill="{fill}" '
          f'transform="translate({tx:.3f} {ty:.3f}) scale({k:.6f})">')
    for gidx, x, y in uses:
        d.add(f'<path d="{glyphs[gidx]}" transform="translate({x} {y})"/>')
    d.add("</g>")


def final():
    d = Doc("Les transferts des MRE bondissent en 2026", DESC, CREAM)
    L, R, C = 80, 1000, 540

    # 1 — marque (subtiel, en haut)
    d.group("bandeau", "Bandeau Maghreb Estates")
    d.rect(0, 0, W, 76, GREEN, gid="bandeau-fond")
    logo_group(d, C, 38, 44, CREAM, gid="logo")
    d.end()

    # 2 — titre + sous-titre
    d.group("titre-bloc", "Titre")
    d.text(C, 170, TITLE_1, 78, GREEN, fam=SERIF, wt=400, anchor="middle", ls=-0.6, gid="titre-1", lnum=True)
    d.text(C, 250, TITLE_2, 78, GREEN_MID, fam=SERIF, wt=400, st="italic", anchor="middle", ls=-0.6, gid="titre-2", lnum=True)
    d.text(C, 304, SUBTITLE, 30, MUTED, wt=400, anchor="middle", gid="sous-titre")
    d.end()

    # 3 — chiffre central
    d.group("chiffre-central", "Chiffre central")
    d.text(C, 376, KICKER, 24, GREEN_MID, wt=500, ls=3.6, anchor="middle", gid="periode")
    hs, gap, us = 188, 24, 42
    hw = measure("116,8", SANS, hs, 500, ls=-4)
    uw = max(measure("milliards", SANS, us, 400), measure("de dirhams", SANS, us, 400))
    x0 = C - (hw + gap + uw) / 2
    d.text(x0, 548, "116,8", hs, GREEN, wt=500, ls=-4, gid="montant")
    d.text(x0 + hw + gap, 496, "milliards", us, GREEN, wt=400, gid="unite-1")
    d.text(x0 + hw + gap, 544, "de dirhams", us, GREEN, wt=400, gid="unite-2")
    d.end()

    # 4/5 — croissance (terracotta, dominante) + écart vs 2022
    d.group("indicateurs", "Indicateurs")
    cl, cr = (L + C) / 2, (C + R) / 2
    d.line(C, 622, C, 754, BORDER, 2, gid="separateur")
    d.text(cl, 690, GROWTH, 96, ACCENT, wt=500, anchor="middle", ls=-1, gid="variation")
    d.text(cl, 744, "par rapport à janvier–octobre 2025", 26, MUTED, wt=400, anchor="middle", gid="variation-txt")
    d.text(cr, 690, "+25,9 milliards", 56, GREEN, wt=500, anchor="middle", gid="ecart")
    d.text(cr, 744, "de dirhams par rapport à 2022", 28, MUTED, wt=400, anchor="middle", gid="ecart-txt")
    d.end()

    # 6 — graphique: colonnes proportionnelles depuis zéro
    d.group("graphique", "Graphique en colonnes")
    d.text(C, 812, "En milliards de dirhams — janvier à octobre", 26, MUTED, wt=400, anchor="middle", gid="legende-graphique")
    base, maxh, vmax, n = 1100, 222, max(MDH), len(YEARS)
    slot, bw = (R - L) / n, 108
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == n - 1
        h = v / vmax * maxh            # zéro à la ligne de base, hauteur ∝ valeur exacte (MDH)
        cx = L + slot * i + slot / 2
        d.path(col_path(cx - bw / 2, base, bw, h, 4), ACCENT if last else BAR, gid=f"colonne-{yr}")
        d.text(cx, base - h - 16, lab, 44 if last else 38, GREEN, wt=600 if last else 500,
               anchor="middle", gid=f"valeur-{yr}")
        d.text(cx, base + 44, yr, 32, GREEN if last else MUTED, wt=600 if last else 400,
               anchor="middle", gid=f"annee-{yr}")
    d.line(L, base, R, base, GREEN, 2, gid="ligne-de-zero")
    d.end()

    # 9/10 — nuance + source
    d.group("pied", "Nuance et source")
    d.line(L, 1178, R, 1178, BORDER, 1.5, gid="filet-pied")
    d.text(C, 1220, NOTE_1, 27, GREEN, wt=400, anchor="middle", gid="nuance-1")
    d.text(C, 1254, NOTE_2, 27, GREEN, wt=400, anchor="middle", gid="nuance-2")
    d.text(C, 1298, SOURCE, 24, MUTED, wt=400, anchor="middle", gid="source")
    d.end()
    return d


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "transferts-mre-2026.svg")
    open(p, "w", encoding="utf-8").write(final().svg())
    print(p, os.path.getsize(p))
