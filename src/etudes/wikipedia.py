"""Lecture du texte source de Wikipédia : grilles de résultats et fiches de match des clubs.

Source : Wikipédia en anglais, licence CC BY-SA 4.0 (récupérée par scripts/etude7_recuperer.py).
"""
from __future__ import annotations

import re
from datetime import datetime

TIRET = r"[-\u2013\u2212]"


def nettoie(v: str) -> str:
    """Retire références, commentaires, liens et mise en forme ; garde le texte affiché."""
    v = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>", " ", v, flags=re.S)
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", v)
    v = re.sub(r"\{\{\s*(?:nowrap|nobold|small)\s*\|([^{}]*)\}\}", r"\1", v, flags=re.I)
    v = re.sub(r"\{\{[^{}]*\}\}|<[^>]+>|'''?|&nbsp;", " ", v)
    return re.sub(r"\s+", " ", v).strip()


def modeles(texte: str, motif: str):
    """(position, contenu) de chaque modèle {{motif ...}}, accolades imbriquées comprises."""
    for m in re.finditer(r"\{\{\s*(?:" + motif + r")\b", texte, flags=re.I):
        i, prof = m.start(), 0
        while i < len(texte):
            if texte.startswith("{{", i):
                prof += 1
                i += 2
            elif texte.startswith("}}", i):
                prof -= 1
                i += 2
                if prof == 0:
                    yield m.start(), texte[m.end():i - 2]
                    break
            else:
                i += 1


def champs(contenu: str) -> dict[str, str]:
    """Paramètres « nom = valeur » d'un modèle, sans couper dans les liens ni les modèles internes."""
    morceaux, prof, cur, i = [], 0, "", 0
    while i < len(contenu):
        deux = contenu[i:i + 2]
        if deux in ("{{", "[["):
            prof += 1
            cur += deux
            i += 2
        elif deux in ("}}", "]]"):
            prof -= 1
            cur += deux
            i += 2
        elif contenu[i] == "|" and prof <= 0:
            morceaux.append(cur)
            cur = ""
            i += 1
        else:
            cur += contenu[i]
            i += 1
    morceaux.append(cur)
    out = {}
    for x in morceaux:
        if "=" in x:
            k, v = x.split("=", 1)
            out[k.strip().lower()] = v.strip()
    return out


def grille(texte: str) -> dict[tuple[str, str], tuple[int, int]]:
    """{(code domicile, code extérieur): (buts, buts)} de la grille « Home \\ Away »."""
    out = {}
    for ligne in re.findall(r"\|\s*(match_[^\n]*)", texte):
        for d, e, v in re.findall(r"match_([^_|=\s]+)_([^_|=\s]+)\s*=\s*((?:\[\[[^\]]*\]\]|\[https?:[^\]]*\]|[^|\n])*)", ligne):
            m = re.search(rf"(\d+)\s*{TIRET}\s*(\d+)", nettoie(v))
            if m:
                out[(d, e)] = (int(m[1]), int(m[2]))
    return out


def titre_section(texte: str, pos: int) -> str:
    """Intertitres qui contiennent la position, du plus large au plus précis."""
    pile = {}
    for m in re.finditer(r"^(=+)\s*(.*?)\s*\1\s*$", texte[:pos], flags=re.M):
        n = len(m[1])
        pile = {k: v for k, v in pile.items() if k < n}
        pile[n] = nettoie(m[2])
    return " > ".join(pile[k] for k in sorted(pile))


def date(v: str):
    m = re.search(r"\{\{\s*(?:start date|dts)[^|]*\|(?:[^|}]*=[^|}]*\|)*(\d{4})\|(\d+)\|(\d+)", v, flags=re.I)
    if m:
        return datetime(int(m[1]), int(m[2]), int(m[3])).date()
    v = re.sub(r"^\w+day,?\s+", "", nettoie(v))
    for f in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d", "%B %d, %Y"):
        m = re.match(r"(\d{1,2} \w+ \d{4}|\d{4}-\d\d-\d\d|\w+ \d{1,2}, \d{4})", v)
        try:
            return datetime.strptime(m[1], f).date() if m else None
        except ValueError:
            continue
    return None


def matchs(texte: str) -> list[dict]:
    """Fiches de match d'une page de club : date, équipes, score, stade, affluence, section."""
    out = []
    for pos, contenu in modeles(texte, r"football ?box(?: collapsible)?"):
        c = champs(contenu)
        s = re.search(rf"(\d+)\s*{TIRET}\s*(\d+)", nettoie(c.get("score", "")))
        a = re.sub(r"[^\d]", "", (re.match(r"[\d,. ]+", nettoie(c.get("attendance", ""))) or [""])[0])
        out.append({"date": date(c.get("date", "")), "domicile": nettoie(c.get("team1", "")), "exterieur": nettoie(c.get("team2", "")),
                    "buts_dom": int(s[1]) if s else None, "buts_ext": int(s[2]) if s else None,
                    "stade": nettoie(c.get("stadium", "")), "affluence": int(a) if a else None,
                    "section": titre_section(texte, pos)})
    return out
