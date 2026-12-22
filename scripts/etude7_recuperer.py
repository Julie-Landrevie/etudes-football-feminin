"""Étude 7 — récupère sur Wikipédia (API officielle, licence CC BY-SA 4.0) le texte source des pages
de saison de la Women's Super League et de ses clubs, dans donnees/wikipedia (environ 1 minute).

    python scripts/etude7_recuperer.py
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[1] / "donnees" / "wikipedia"
AGENT = "football-feminin-donnees-ouvertes/0.1 (+https://github.com/Julie-Landrevie)"
PAUSE = 1.5
SAISONS = range(2018, 2027)
TITRES = ["{s} Women's Super League", "{s} FA Women's Super League", "{s} FA WSL"]
CLUB = re.compile(r"(W\.F\.C\.|L\.F\.C\.|Women|\(women\)|Ladies|Lionesses).* season$")


def tiret(a):
    return f"{a}\u2013{str(a + 1)[2:]}"


def api(langue="en", **params):
    params.update(format="json", formatversion=2)
    url = f"https://{langue}.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}"
    for essai in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            time.sleep(PAUSE)
            return d
        except Exception as e:
            if essai == 3:
                print("  demande abandonnée :", e)
                return {}
            time.sleep(5 * (essai + 1))


def textes(titres, langue="en"):
    """{titre demandé: (titre réel, texte)} ; suit les redirections, ignore les pages absentes."""
    out = {}
    for i in range(0, len(titres), 8):
        lot = titres[i:i + 8]
        q = api(langue, action="query", prop="revisions", rvprop="content", rvslots="main",
                titles="|".join(lot), redirects=1).get("query", {})
        suite = {x["from"]: x["to"] for x in q.get("normalized", []) + q.get("redirects", [])}
        pages = {p["title"]: p for p in q.get("pages", []) if p.get("revisions")}
        for t in lot:
            reel, vus = t, set()
            while reel in suite and reel not in vus:
                vus.add(reel)
                reel = suite[reel]
            if reel in pages:
                out[t] = (reel, pages[reel]["revisions"][0]["slots"]["main"]["content"])
    return out


def pages_clubs(a):
    """Titres des pages de saison des clubs féminins anglais, par recherche."""
    s, titres = tiret(a), set()
    for mot in ("W.F.C.", "Women", "L.F.C.", "Lionesses"):
        d = api(action="query", list="search", srlimit=50, srnamespace=0,
                srsearch=f'intitle:"{s}" intitle:season intitle:"{mot}" "Women\'s Super League"')
        titres |= {x["title"] for x in d.get("query", {}).get("search", [])}
    return sorted(t for t in titres if t.startswith(s) and CLUB.search(t))


def ecrit(chemin, titre, texte):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(titre + "\n" + texte, encoding="utf-8")


def main():
    for a in SAISONS:
        ligue = textes([t.format(s=tiret(a)) for t in TITRES])
        if ligue:
            titre, texte = max(ligue.values(), key=lambda x: x[1].count("| match_"))
            ecrit(DOSSIER / "championnats" / "Angleterre" / f"{a}.txt", titre, texte)
        clubs = textes(pages_clubs(a))
        for titre, texte in clubs.values():
            ecrit(DOSSIER / "clubs" / str(a) / (re.sub(r"[^A-Za-z0-9]+", "_", titre) + ".txt"), titre, texte)
        print(f"{tiret(a)} : championnat {'trouvé' if ligue else 'absent'}, {len(clubs)} pages de clubs")


if __name__ == "__main__":
    main()
