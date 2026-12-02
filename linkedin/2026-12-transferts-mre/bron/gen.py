#!/usr/bin/env python3
"""Generate three LinkedIn infographic variants (1080x1350) as editable SVG.

Data verified against Office des Changes, IMEE octobre 2026 (p.2 chart, p.5 table):
2022 90.887 / 2023 96.527 / 2024 101.411 / 2025 103.180 / 2026 116.795 MDH, +13,2 %.
"""
import base64
import os
import sys
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

W, H = 1080, 1350
NB = " "  # espace insécable (French typography before % and :)

# ---------------------------------------------------------------- data
YEARS = ["2022", "2023", "2024", "2025", "2026"]
MDH = [90887, 96527, 101411, 103180, 116795]          # exact values (bar heights)
LABELS = ["90,9", "96,5", "101,4", "103,2", "116,8"]  # rounded labels (milliards)

TITLE = "La diaspora marocaine en chiffres."
SUBTITLE = "Transferts de fonds des MRE — janvier à octobre"
HERO = "116,8"
HERO_UNIT = "milliards de dirhams"
HERO_KICKER = "JANVIER À OCTOBRE 2026"
GROWTH = f"+13,2{NB}%"
GROWTH_TXT = "par rapport à 2025"
INSIGHT_STRONG = "25,9 milliards de dirhams"
INSIGHT_REST = "supplémentaires par rapport à 2022."
CHART_CAPTION = "En milliards de dirhams — cumul de janvier à octobre"
SOURCE_1 = f"Source{NB}: Office des Changes — Indicateurs mensuels des échanges extérieurs,"
SOURCE_2 = "octobre 2026. Données provisoires."
NOTE = "Les transferts MRE ne correspondent pas exclusivement à des investissements immobiliers."
URL = "www.oc.gov.ma/sites/default/files/2026-11/IMEE_Octobre_2026_0.pdf"
BRAND = "Maghreb Estates"

# ---------------------------------------------------------------- fonts
FS = os.path.join(HERE, "node_modules", "@fontsource")
FONT_FILES = {}
for _w in (300, 400, 500, 600):
    for _s in ("normal", "italic"):
        FONT_FILES[("Cormorant Garamond", _w, _s)] = f"cormorant-garamond/files/cormorant-garamond-latin-{_w}-{_s}.woff2"
    FONT_FILES[("Jost", _w, "normal")] = f"jost/files/jost-latin-{_w}-normal.woff2"
for _w in (300, 400, 500):
    FONT_FILES[("DM Mono", _w, "normal")] = f"dm-mono/files/dm-mono-latin-{_w}-normal.woff2"

SERIF, SANS, MONO = "Cormorant Garamond", "Jost", "DM Mono"

# Maghreb Estates stijlgids v1.0 (mei 2026)
GREEN, GREEN_MID, GREEN_LIGHT = "#1C2E1D", "#34522e", "#e8f0e8"
CREAM, CREAM_DARK, CARD = "#F5F1E8", "#ece7db", "#FEFCF8"
BORDER, MUTED, ACCENT, GOLD = "#d8d1c4", "#55685a", "#C4622D", "#C9A84C"
# cream over dark green at fixed opacities, as solid hex (editable)
ON_DARK_60, ON_DARK_68, ON_DARK_RULE = "#9ea397", "#adb1a5", "#3c4b3b"
_tt = {}


def _font(fam, wt, st="normal"):
    k = (fam, wt, st)
    if k not in _tt:
        _tt[k] = TTFont(os.path.join(FS, FONT_FILES[k]))
    return _tt[k]


def measure(s, fam, size, wt=400, st="normal", ls=0.0):
    """Advance width of a string in px (no kerning; letter-spacing in px)."""
    f = _font(fam, wt, st)
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    w = sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s)
    return w / upm * size + ls * len(s)


def font_face_css(used):
    css = []
    for (fam, wt, st) in sorted(used):
        data = open(os.path.join(FS, FONT_FILES[(fam, wt, st)]), "rb").read()
        b64 = base64.b64encode(data).decode()
        css.append(
            f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{wt};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(css)


# ---------------------------------------------------------------- svg helpers
class Doc:
    def __init__(self, title, desc, bg):
        self.parts = []
        self.used = set()
        self.title = title
        self.desc = desc
        self.bg = bg

    def add(self, s):
        self.parts.append(s)

    def group(self, gid, label=None):
        lab = f' data-name="{escape(label)}"' if label else ""
        self.add(f'<g id="{gid}"{lab}>')

    def end(self):
        self.add("</g>")

    def rect(self, x, y, w, h, fill, rx=0, gid=None):
        i = f' id="{gid}"' if gid else ""
        r = f' rx="{rx}"' if rx else ""
        self.add(f'<rect{i} x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"{r} fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke, sw=1, gid=None):
        i = f' id="{gid}"' if gid else ""
        self.add(f'<line{i} x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self, d, fill, gid=None):
        i = f' id="{gid}"' if gid else ""
        self.add(f'<path{i} d="{d}" fill="{fill}"/>')

    def text(self, x, y, runs, size, fill, fam=SANS, wt=400, st="normal",
             anchor="start", ls=0, gid=None, tnum=False, lnum=False):
        """runs: str or list of (text, overrides-dict) for inline tspans."""
        if isinstance(runs, str):
            runs = [(runs, {})]
        i = f' id="{gid}"' if gid else ""
        style = f"font-family:'{fam}';font-size:{size}px;font-weight:{wt};font-style:{st}"
        if ls:
            style += f";letter-spacing:{ls}px"
        if tnum:
            style += ";font-variant-numeric:tabular-nums"
        if lnum:
            style += ";font-variant-numeric:lining-nums;font-feature-settings:'lnum' 1"
        self.used.add((fam, wt, st))
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        inner = []
        for txt, o in runs:
            if not o:
                inner.append(escape(txt))
                continue
            st2 = []
            f2 = o.get("fam", fam)
            w2 = o.get("wt", wt)
            s2 = o.get("st", st)
            if "fam" in o:
                st2.append(f"font-family:'{f2}'")
            if "size" in o:
                st2.append(f"font-size:{o['size']}px")
            if "wt" in o:
                st2.append(f"font-weight:{w2}")
            if "st" in o:
                st2.append(f"font-style:{s2}")
            if "ls" in o:
                st2.append(f"letter-spacing:{o['ls']}px")
            self.used.add((f2, w2, s2))
            fl = f' fill="{o["fill"]}"' if "fill" in o else ""
            dx = f' dx="{o["dx"]}"' if "dx" in o else ""
            inner.append(f'<tspan style="{";".join(st2)}"{fl}{dx}>{escape(txt)}</tspan>')
        self.add(f'<text{i} x="{x:.2f}" y="{y:.2f}" style="{style}" fill="{fill}"{a} xml:space="preserve">{"".join(inner)}</text>')

    def svg(self):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" lang="fr">\n'
            f"<title id=\"t\">{escape(self.title)}</title>\n<desc id=\"d\">{escape(self.desc)}</desc>\n"
            f"<defs><style>\n{font_face_css(self.used)}\n"
            "text{font-kerning:normal;text-rendering:geometricPrecision}\n"
            "</style></defs>\n"
            f'<rect id="fond" width="{W}" height="{H}" fill="{self.bg}"/>\n'
        )
        return head + "\n".join(self.parts) + "\n</svg>\n"


def col_path(x, y_base, w, h, r):
    """Column with rounded data-end (top) and square baseline."""
    r = min(r, w / 2, h)
    return (f"M{x:.2f},{y_base:.2f} V{y_base - h + r:.2f} Q{x:.2f},{y_base - h:.2f} {x + r:.2f},{y_base - h:.2f} "
            f"H{x + w - r:.2f} Q{x + w:.2f},{y_base - h:.2f} {x + w:.2f},{y_base - h + r:.2f} V{y_base:.2f} Z")


def bar_path(x_base, y, len_, h, r):
    """Horizontal bar with rounded data-end (right) and square baseline (left)."""
    r = min(r, h / 2, len_)
    x2 = x_base + len_
    return (f"M{x_base:.2f},{y:.2f} H{x2 - r:.2f} Q{x2:.2f},{y:.2f} {x2:.2f},{y + r:.2f} "
            f"V{y + h - r:.2f} Q{x2:.2f},{y + h:.2f} {x2 - r:.2f},{y + h:.2f} H{x_base:.2f} Z")


DESC = ("Transferts de fonds des Marocains résidant à l'étranger, cumul de janvier à octobre, "
        "en milliards de dirhams : 2022 : 90,9 ; 2023 : 96,5 ; 2024 : 101,4 ; 2025 : 103,2 ; "
        "2026 : 116,8 (+13,2 % par rapport à 2025). Source : Office des Changes, IMEE octobre 2026, "
        "données provisoires.")


# ================================================================= VARIANT A
def variant_a():
    """Éditorial — crème, links uitgelijnd, chiffre en tête, colonne 2026 en vert foncé."""
    d = Doc("La diaspora marocaine en chiffres — variante A", DESC, CREAM)
    L, R = 80, 1000
    BAR = "#d3cbbd"

    d.group("entete", "En-tête Maghreb Estates")
    d.text(L, 102, BRAND, 36, GREEN, fam=SERIF, wt=600, gid="marque")
    d.text(R, 98, "TRANSFERTS MRE · 2022–2026", 16, GREEN_MID, wt=500, ls=3.2, anchor="end", gid="rubrique")
    d.line(L, 128, R, 128, GREEN, 1.5)
    d.end()

    d.group("titre-bloc", "Titre")
    d.text(L, 232, "La diaspora marocaine", 86, GREEN, fam=SERIF, wt=400, ls=-0.8, gid="titre-1")
    d.text(L, 314, "en chiffres.", 86, GREEN_MID, fam=SERIF, wt=400, st="italic", ls=-0.8, gid="titre-2")
    d.text(L, 368, SUBTITLE, 28, MUTED, wt=400, gid="sous-titre")
    d.end()

    d.group("chiffre-central", "Chiffre central")
    d.text(L, 448, HERO_KICKER, 17, GREEN_MID, wt=500, ls=3.4, gid="periode")
    hs = 196
    d.text(L - 8, 622, HERO, hs, GREEN, wt=500, ls=-4, gid="montant")
    ux = L - 8 + measure(HERO, SANS, hs, 500, ls=-4) + 22
    d.text(ux, 568, "milliards", 40, GREEN, wt=400, gid="unite-1")
    d.text(ux, 614, "de dirhams", 40, GREEN, wt=400, gid="unite-2")
    d.end()

    d.group("croissance", "Croissance")
    d.text(L, 706, [(GROWTH, {}), ("  " + GROWTH_TXT, {"wt": 400, "size": 29, "fill": MUTED})],
           40, GREEN, wt=500, gid="variation")
    d.end()

    d.group("graphique", "Graphique en colonnes")
    d.line(L, 754, R, 754, BORDER, 1.5)
    d.text(L, 796, CHART_CAPTION, 22, MUTED, wt=400, gid="legende-graphique")
    base, maxh, vmax, n = 1048, 184, max(MDH), len(YEARS)
    slot, bw = (R - L) / n, 84
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == n - 1
        h = v / vmax * maxh
        cx = L + slot * i + slot / 2
        d.path(col_path(cx - bw / 2, base, bw, h, 4), GREEN if last else BAR, gid=f"colonne-{yr}")
        d.text(cx, base - h - 16, lab, 32 if last else 28, GREEN, fam=MONO, wt=500 if last else 400,
               anchor="middle", gid=f"valeur-{yr}")
        d.text(cx, base + 40, yr, 24, GREEN if last else MUTED, fam=MONO, wt=500 if last else 400,
               anchor="middle", gid=f"annee-{yr}")
    d.line(L, base, R, base, GREEN, 1.5, gid="ligne-de-base")
    d.end()

    d.group("apercu", "Aperçu complémentaire")
    d.text(L, 1146, [(INSIGHT_STRONG, {"wt": 500}), (" " + INSIGHT_REST, {"wt": 400, "fill": MUTED})],
           29, GREEN, gid="apercu-texte")
    d.end()

    d.group("pied", "Source et mention")
    d.line(L, 1182, R, 1182, BORDER, 1.5)
    d.text(L, 1216, SOURCE_1, 20, MUTED, wt=400, gid="source-1")
    d.text(L, 1242, SOURCE_2, 20, MUTED, wt=400, gid="source-2")
    d.text(L, 1272, NOTE, 20, GREEN, wt=400, gid="mention")
    d.text(L, 1302, URL, 15, MUTED, fam=MONO, wt=400, gid="url")
    d.end()
    return d


# ================================================================= VARIANT B
def variant_b():
    """Nuit — vert foncé plein, barres horizontales, 2026 en crème."""
    d = Doc("La diaspora marocaine en chiffres — variante B", DESC, GREEN)
    L, R = 80, 1000
    SOFT = "#4a6444"

    d.group("titre-bloc", "Titre")
    d.text(L, 104, SUBTITLE.upper().replace("—", "·"), 16, ON_DARK_68, wt=500, ls=3.2, gid="sur-titre")
    d.text(L, 206, "La diaspora marocaine", 84, CREAM, fam=SERIF, wt=400, ls=-0.8, gid="titre-1")
    d.text(L, 288, "en chiffres.", 84, ON_DARK_60, fam=SERIF, wt=400, st="italic", ls=-0.8, gid="titre-2")
    d.end()

    d.line(L, 336, R, 336, ON_DARK_RULE, 1.5)
    d.group("chiffre-central", "Chiffre central")
    d.text(L, 390, HERO_KICKER, 16, ON_DARK_68, wt=500, ls=3.2, gid="periode")
    d.text(L - 8, 550, HERO, 190, CREAM, wt=300, ls=-3, gid="montant")
    d.text(L, 630, HERO_UNIT, 38, CREAM, wt=300, gid="unite")
    d.end()

    cx = 652
    d.line(cx - 44, 364, cx - 44, 638, ON_DARK_RULE, 1.5)
    d.group("indicateurs", "Indicateurs")
    d.text(cx, 442, GROWTH, 64, CREAM, wt=400, gid="variation")
    d.text(cx, 480, GROWTH_TXT, 24, ON_DARK_68, wt=400, gid="variation-txt")
    d.text(cx, 558, "25,9 milliards", 42, CREAM, wt=400, gid="ecart")
    d.text(cx, 594, "de dirhams supplémentaires", 24, ON_DARK_68, wt=400, gid="ecart-txt-1")
    d.text(cx, 624, "par rapport à 2022.", 24, ON_DARK_68, wt=400, gid="ecart-txt-2")
    d.end()
    d.line(L, 668, R, 668, ON_DARK_RULE, 1.5)

    d.group("graphique", "Graphique en barres")
    d.text(L, 718, CHART_CAPTION, 22, ON_DARK_68, wt=400, gid="legende-graphique")
    x0 = L + 104
    maxlen = R - x0 - 124
    vmax, top, row, bh = max(MDH), 756, 76, 42
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == len(YEARS) - 1
        y = top + i * row
        ln = v / vmax * maxlen
        d.text(L, y + bh / 2 + 8, yr, 24, CREAM if last else ON_DARK_68, fam=MONO, wt=500 if last else 400,
               gid=f"annee-{yr}")
        d.path(bar_path(x0, y, ln, bh, 4), CREAM if last else SOFT, gid=f"barre-{yr}")
        d.text(x0 + ln + 18, y + bh / 2 + 10, lab, 30 if last else 27, CREAM if last else ON_DARK_68,
               fam=MONO, wt=500 if last else 400, gid=f"valeur-{yr}")
    d.line(x0, top - 14, x0, top + 4 * row + bh + 14, ON_DARK_60, 1.5, gid="ligne-de-base")
    d.end()

    d.group("pied", "Source, mention et marque")
    d.line(L, 1150, R, 1150, ON_DARK_RULE, 1.5)
    d.text(L, 1186, SOURCE_1, 20, ON_DARK_68, wt=400, gid="source-1")
    d.text(L, 1212, SOURCE_2, 20, ON_DARK_68, wt=400, gid="source-2")
    d.text(L, 1244, NOTE, 20, CREAM, wt=400, gid="mention")
    d.text(L, 1306, BRAND, 36, CREAM, fam=SERIF, wt=600, gid="marque")
    d.text(R, 1302, URL, 15, ON_DARK_68, fam=MONO, wt=400, anchor="end", gid="url")
    d.end()
    return d


# ================================================================= VARIANT C
def variant_c():
    """Rapport — bandeau vert, composition centrée, indicateurs, colonne 2026 en terracotta."""
    d = Doc("La diaspora marocaine en chiffres — variante C", DESC, CARD)
    L, R, C = 80, 1000, 540
    BAR = "#d3cbbd"

    d.group("bandeau", "Bandeau Maghreb Estates")
    d.rect(0, 0, W, 100, GREEN)
    d.text(L, 63, BRAND, 34, CREAM, fam=SERIF, wt=600, gid="marque")
    d.text(R, 59, "CHIFFRES CLÉS · 2022–2026", 15, ON_DARK_68, wt=500, ls=3.2, anchor="end", gid="rubrique")
    d.end()

    d.group("titre-bloc", "Titre")
    d.text(C, 212, [("La diaspora marocaine ", {}), ("en chiffres.", {"st": "italic", "fill": GREEN_MID})],
           66, GREEN, fam=SERIF, wt=400, anchor="middle", ls=-0.6, gid="titre")
    d.text(C, 262, SUBTITLE, 27, MUTED, wt=400, anchor="middle", gid="sous-titre")
    d.end()

    d.group("chiffre-central", "Chiffre central")
    d.text(C, 340, HERO_KICKER, 16, GREEN_MID, wt=500, ls=3.4, anchor="middle", gid="periode")
    d.text(C, 498, HERO, 180, GREEN, wt=500, ls=-3, anchor="middle", gid="montant")
    d.text(C, 580, HERO_UNIT, 38, GREEN, wt=400, anchor="middle", gid="unite")
    d.end()

    d.group("indicateurs", "Indicateurs")
    d.line(L, 624, R, 624, BORDER, 1.5)
    d.line(C, 644, C, 740, BORDER, 1.5)
    d.text((L + C) / 2, 686, GROWTH, 48, GREEN, wt=500, anchor="middle", gid="variation")
    d.text((L + C) / 2, 724, GROWTH_TXT, 23, MUTED, wt=400, anchor="middle", gid="variation-txt")
    d.text((C + R) / 2, 686, "+25,9 milliards", 48, GREEN, wt=500, anchor="middle", gid="ecart")
    d.text((C + R) / 2, 724, "de dirhams par rapport à 2022", 23, MUTED, wt=400, anchor="middle", gid="ecart-txt")
    d.line(L, 760, R, 760, BORDER, 1.5)
    d.end()

    d.group("graphique", "Graphique en colonnes")
    d.text(C, 806, CHART_CAPTION, 21, MUTED, wt=400, anchor="middle", gid="legende-graphique")
    base, maxh, vmax, n = 1096, 206, max(MDH), len(YEARS)
    slot, bw = (R - L) / n, 76
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == n - 1
        h = v / vmax * maxh
        cx = L + slot * i + slot / 2
        d.path(col_path(cx - bw / 2, base, bw, h, 4), ACCENT if last else BAR, gid=f"colonne-{yr}")
        d.text(cx, base - h - 16, lab, 30 if last else 27, GREEN, fam=MONO, wt=500 if last else 400,
               anchor="middle", gid=f"valeur-{yr}")
        d.text(cx, base + 38, yr, 23, GREEN if last else MUTED, fam=MONO, wt=500 if last else 400,
               anchor="middle", gid=f"annee-{yr}")
    d.line(L, base, R, base, GREEN, 1.5, gid="ligne-de-base")
    d.end()

    d.group("pied", "Source et mention")
    d.line(L, 1176, R, 1176, BORDER, 1.5)
    d.text(C, 1212, SOURCE_1, 20, MUTED, wt=400, anchor="middle", gid="source-1")
    d.text(C, 1238, SOURCE_2, 20, MUTED, wt=400, anchor="middle", gid="source-2")
    d.text(C, 1270, NOTE, 20, GREEN, wt=400, anchor="middle", gid="mention")
    d.text(C, 1300, URL, 15, MUTED, fam=MONO, wt=400, anchor="middle", gid="url")
    d.end()
    return d


if __name__ == "__main__":
    for name, fn in [("A", variant_a), ("B", variant_b), ("C", variant_c)]:
        doc = fn()
        p = os.path.join(OUT, f"variante-{name}.svg")
        open(p, "w", encoding="utf-8").write(doc.svg())
        print(p, os.path.getsize(p))
