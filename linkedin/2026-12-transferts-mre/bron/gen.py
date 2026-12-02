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
FONT_FILES = {
    ("Manrope", 300, "normal"): "manrope/files/manrope-latin-300-normal.woff2",
    ("Manrope", 400, "normal"): "manrope/files/manrope-latin-400-normal.woff2",
    ("Manrope", 500, "normal"): "manrope/files/manrope-latin-500-normal.woff2",
    ("Manrope", 600, "normal"): "manrope/files/manrope-latin-600-normal.woff2",
    ("Manrope", 700, "normal"): "manrope/files/manrope-latin-700-normal.woff2",
    ("Playfair Display", 400, "normal"): "playfair-display/files/playfair-display-latin-400-normal.woff2",
    ("Playfair Display", 500, "normal"): "playfair-display/files/playfair-display-latin-500-normal.woff2",
    ("Playfair Display", 400, "italic"): "playfair-display/files/playfair-display-latin-400-italic.woff2",
}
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

    def text(self, x, y, runs, size, fill, fam="Manrope", wt=400, st="normal",
             anchor="start", ls=0, gid=None, tnum=False):
        """runs: str or list of (text, overrides-dict) for inline tspans."""
        if isinstance(runs, str):
            runs = [(runs, {})]
        i = f' id="{gid}"' if gid else ""
        style = f"font-family:'{fam}';font-size:{size}px;font-weight:{wt};font-style:{st}"
        if ls:
            style += f";letter-spacing:{ls}px"
        if tnum:
            style += ";font-variant-numeric:tabular-nums"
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
    """Éditorial clair — number-led, warm off-white, navy emphasis column."""
    BG, NAVY, INK, MUTED, SOFT, RULE = "#f5f3ee", "#0c1c3a", "#10131a", "#5c6472", "#c3cad8", "#d6d9e0"
    d = Doc("La diaspora marocaine en chiffres — variante A", DESC, BG)
    L, R = 80, 1000

    d.group("entete", "En-tête Maghreb Estates")
    d.text(L, 100, BRAND, 30, NAVY, fam="Playfair Display", wt=500, ls=0.4, gid="marque")
    d.text(R, 99, "TRANSFERTS MRE · 2022–2026", 17, MUTED, wt=600, ls=2.4, anchor="end", gid="rubrique")
    d.line(L, 128, R, 128, NAVY, 1.5)
    d.end()

    d.group("titre-bloc", "Titre")
    d.text(L, 224, "La diaspora marocaine", 70, NAVY, fam="Playfair Display", wt=400, gid="titre-1")
    d.text(L, 302, "en chiffres.", 70, NAVY, fam="Playfair Display", wt=400, gid="titre-2")
    d.text(L, 356, SUBTITLE, 28, MUTED, wt=500, gid="sous-titre")
    d.end()

    d.group("chiffre-central", "Chiffre central")
    d.text(L, 440, HERO_KICKER, 19, NAVY, wt=700, ls=2.6, gid="periode")
    hero_size = 188
    d.text(L - 6, 610, HERO, hero_size, NAVY, wt=600, ls=-4, gid="montant")
    hw = measure(HERO, "Manrope", hero_size, 600, ls=-4)
    ux = L - 6 + hw + 26
    d.text(ux, 556, "milliards", 38, NAVY, wt=500, gid="unite-1")
    d.text(ux, 602, "de dirhams", 38, NAVY, wt=500, gid="unite-2")
    d.end()

    d.group("croissance", "Croissance")
    d.text(L, 680, [(GROWTH, {}), ("  " + GROWTH_TXT, {"wt": 500, "size": 29, "fill": MUTED})],
           38, NAVY, wt=700, gid="variation")
    d.end()

    d.group("graphique", "Graphique en colonnes")
    d.line(L, 730, R, 730, RULE, 1)
    d.text(L, 774, CHART_CAPTION, 22, MUTED, wt=500, gid="legende-graphique")
    base, maxh, vmax, n = 1036, 190, max(MDH), len(YEARS)
    slot, bw = (R - L) / n, 84
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == n - 1
        h = v / vmax * maxh
        cx = L + slot * i + slot / 2
        d.path(col_path(cx - bw / 2, base, bw, h, 4), NAVY if last else SOFT, gid=f"colonne-{yr}")
        d.text(cx, base - h - 16, lab, 34 if last else 29, NAVY if last else INK, wt=700 if last else 600,
               anchor="middle", gid=f"valeur-{yr}")
        d.text(cx, base + 40, yr, 25, NAVY if last else MUTED, wt=700 if last else 500, anchor="middle",
               tnum=True, gid=f"annee-{yr}")
    d.line(L, base, R, base, NAVY, 1.5, gid="ligne-de-base")
    d.end()

    d.group("apercu", "Aperçu complémentaire")
    d.text(L, 1138, [(INSIGHT_STRONG, {"wt": 700, "fill": NAVY}), (" " + INSIGHT_REST, {})],
           28, INK, wt=500, gid="apercu-texte")
    d.end()

    d.group("pied", "Source et mention")
    d.line(L, 1176, R, 1176, RULE, 1)
    d.text(L, 1210, SOURCE_1, 20, MUTED, wt=500, gid="source-1")
    d.text(L, 1236, SOURCE_2, 20, MUTED, wt=500, gid="source-2")
    d.text(L, 1266, NOTE, 20, INK, wt=500, gid="mention")
    d.text(L, 1296, URL, 17, MUTED, wt=400, gid="url")
    d.end()
    return d


# ================================================================= VARIANT B
def variant_b():
    """Nuit — full navy, horizontal bars, two-column stat header, ivory emphasis."""
    BG, IVORY, MUTED, SOFT, RULE = "#0c1c3a", "#f5f3ee", "#a9b3c6", "#43557a", "#2a3a5a"
    d = Doc("La diaspora marocaine en chiffres — variante B", DESC, BG)
    L, R = 80, 1000

    d.group("titre-bloc", "Titre")
    d.text(L, 106, SUBTITLE.upper().replace("—", "·"), 17, MUTED, wt=600, ls=2.4, gid="sur-titre")
    d.text(L, 200, "La diaspora marocaine", 72, IVORY, fam="Playfair Display", wt=400, gid="titre-1")
    d.text(L, 280, "en chiffres.", 72, IVORY, fam="Playfair Display", wt=400, st="italic", gid="titre-2")
    d.end()

    d.line(L, 334, R, 334, RULE, 1.5)
    d.group("chiffre-central", "Chiffre central")
    d.text(L, 388, HERO_KICKER, 18, MUTED, wt=600, ls=2.4, gid="periode")
    d.text(L - 6, 556, HERO, 184, IVORY, wt=300, ls=-3, gid="montant")
    d.text(L, 612, HERO_UNIT, 36, IVORY, wt=500, gid="unite")
    d.end()

    cx = 656
    d.line(cx - 44, 362, cx - 44, 630, RULE, 1.5)
    d.group("indicateurs", "Indicateurs")
    d.text(cx, 440, GROWTH, 62, IVORY, wt=600, gid="variation")
    d.text(cx, 478, GROWTH_TXT, 24, MUTED, wt=500, gid="variation-txt")
    d.text(cx, 556, "25,9 milliards", 40, IVORY, wt=600, gid="ecart")
    d.text(cx, 592, "de dirhams supplémentaires", 24, MUTED, wt=500, gid="ecart-txt-1")
    d.text(cx, 622, "par rapport à 2022.", 24, MUTED, wt=500, gid="ecart-txt-2")
    d.end()
    d.line(L, 660, R, 660, RULE, 1.5)

    d.group("graphique", "Graphique en barres")
    d.text(L, 712, CHART_CAPTION, 22, MUTED, wt=500, gid="legende-graphique")
    x0 = L + 104
    maxlen = R - x0 - 128
    vmax, top, row, bh = max(MDH), 752, 76, 42
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == len(YEARS) - 1
        y = top + i * row
        ln = v / vmax * maxlen
        d.text(L, y + bh / 2 + 9, yr, 26, IVORY if last else MUTED, wt=700 if last else 500, tnum=True,
               gid=f"annee-{yr}")
        d.path(bar_path(x0, y, ln, bh, 4), IVORY if last else SOFT, gid=f"barre-{yr}")
        d.text(x0 + ln + 18, y + bh / 2 + 11, lab, 32 if last else 28, IVORY if last else MUTED,
               wt=700 if last else 500, gid=f"valeur-{yr}")
    d.line(x0, top - 14, x0, top + 4 * row + bh + 14, MUTED, 1.5, gid="ligne-de-base")
    d.end()

    d.group("pied", "Source, mention et marque")
    d.line(L, 1150, R, 1150, RULE, 1.5)
    d.text(L, 1186, SOURCE_1, 20, MUTED, wt=500, gid="source-1")
    d.text(L, 1212, SOURCE_2, 20, MUTED, wt=500, gid="source-2")
    d.text(L, 1244, NOTE, 20, IVORY, wt=500, gid="mention")
    d.text(L, 1304, BRAND, 30, IVORY, fam="Playfair Display", wt=500, ls=0.4, gid="marque")
    d.text(R, 1302, URL, 17, MUTED, wt=400, anchor="end", gid="url")
    d.end()
    return d


# ================================================================= VARIANT C
def variant_c():
    """Rapport — navy masthead band, centred hero, indicator row, brand-accent 2026 column."""
    BG, NAVY, INK, MUTED, SOFT, RULE, ACCENT = "#fbfbf9", "#0c1c3a", "#10131a", "#5c6472", "#c8ceda", "#dfe2e8", "#d04a02"
    IV = "#f5f3ee"
    d = Doc("La diaspora marocaine en chiffres — variante C", DESC, BG)
    L, R, C = 80, 1000, 540

    d.group("bandeau", "Bandeau Maghreb Estates")
    d.rect(0, 0, W, 96, NAVY)
    d.text(L, 60, BRAND, 28, IV, fam="Playfair Display", wt=500, ls=0.4, gid="marque")
    d.text(R, 59, "OFFICE DES CHANGES · OCTOBRE 2026", 16, "#a9b3c6", wt=600, ls=2.2, anchor="end", gid="rubrique")
    d.end()

    d.group("titre-bloc", "Titre")
    d.text(C, 204, TITLE, 58, NAVY, fam="Playfair Display", wt=400, anchor="middle", gid="titre")
    d.text(C, 254, SUBTITLE, 27, MUTED, wt=500, anchor="middle", gid="sous-titre")
    d.end()

    d.group("chiffre-central", "Chiffre central")
    d.text(C, 334, HERO_KICKER, 18, MUTED, wt=700, ls=2.6, anchor="middle", gid="periode")
    d.text(C, 504, HERO, 176, NAVY, wt=600, ls=-3, anchor="middle", gid="montant")
    d.text(C, 560, HERO_UNIT, 36, NAVY, wt=500, anchor="middle", gid="unite")
    d.end()

    d.group("indicateurs", "Indicateurs")
    d.line(L, 610, R, 610, RULE, 1)
    d.line(C, 630, C, 726, RULE, 1)
    d.text((L + C) / 2, 672, GROWTH, 46, NAVY, wt=700, anchor="middle", gid="variation")
    d.text((L + C) / 2, 710, GROWTH_TXT, 23, MUTED, wt=500, anchor="middle", gid="variation-txt")
    d.text((C + R) / 2, 672, "+25,9 milliards", 46, NAVY, wt=700, anchor="middle", gid="ecart")
    d.text((C + R) / 2, 710, "de dirhams par rapport à 2022", 23, MUTED, wt=500, anchor="middle", gid="ecart-txt")
    d.line(L, 746, R, 746, RULE, 1)
    d.end()

    d.group("graphique", "Graphique en colonnes")
    d.text(C, 794, CHART_CAPTION, 21, MUTED, wt=500, anchor="middle", gid="legende-graphique")
    base, maxh, vmax, n = 1090, 214, max(MDH), len(YEARS)
    slot, bw = (R - L) / n, 76
    for i, (yr, v, lab) in enumerate(zip(YEARS, MDH, LABELS)):
        last = i == n - 1
        h = v / vmax * maxh
        cx = L + slot * i + slot / 2
        d.path(col_path(cx - bw / 2, base, bw, h, 4), ACCENT if last else SOFT, gid=f"colonne-{yr}")
        d.text(cx, base - h - 16, lab, 32 if last else 28, NAVY if last else INK, wt=700 if last else 600,
               anchor="middle", gid=f"valeur-{yr}")
        d.text(cx, base + 38, yr, 24, NAVY if last else MUTED, wt=700 if last else 500, anchor="middle",
               tnum=True, gid=f"annee-{yr}")
    d.line(L, base, R, base, NAVY, 1.5, gid="ligne-de-base")
    d.end()

    d.group("pied", "Source et mention")
    d.line(L, 1170, R, 1170, RULE, 1)
    d.text(C, 1206, SOURCE_1, 20, MUTED, wt=500, anchor="middle", gid="source-1")
    d.text(C, 1232, SOURCE_2, 20, MUTED, wt=500, anchor="middle", gid="source-2")
    d.text(C, 1264, NOTE, 20, INK, wt=500, anchor="middle", gid="mention")
    d.text(C, 1294, URL, 17, MUTED, wt=400, anchor="middle", gid="url")
    d.end()
    return d


if __name__ == "__main__":
    for name, fn in [("A", variant_a), ("B", variant_b), ("C", variant_c)]:
        doc = fn()
        p = os.path.join(OUT, f"variante-{name}.svg")
        open(p, "w", encoding="utf-8").write(doc.svg())
        print(p, os.path.getsize(p))
