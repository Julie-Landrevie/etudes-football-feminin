"""Study 7 — fetches from Wikipedia (official API, CC BY-SA 4.0 licence) the source text of the season
pages of the Women’s Super League and its clubs, into data/wikipedia (about 1 minute).

    python scripts/study7_fetch.py
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "data" / "wikipedia"
AGENT = "womens-football-open-data/0.1 (+https://github.com/Julie-Landrevie)"
PAUSE = 1.5
SEASONS = range(2018, 2027)
TITLES = ["{s} Women's Super League", "{s} FA Women's Super League", "{s} FA WSL"]
CLUB = re.compile(r"(W\.F\.C\.|L\.F\.C\.|Women|\(women\)|Ladies|Lionesses).* season$")


def season_label(a):
    return f"{a}\u2013{str(a + 1)[2:]}"


def api(lang="en", **params):
    params.update(format="json", formatversion=2)
    url = f"https://{lang}.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            time.sleep(PAUSE)
            return d
        except Exception as e:
            if attempt == 3:
                print("  request abandoned:", e)
                return {}
            time.sleep(5 * (attempt + 1))


def texts(titles, lang="en"):
    """{requested title: (actual title, text)}; follows redirects, ignores missing pages."""
    out = {}
    for i in range(0, len(titles), 8):
        batch = titles[i:i + 8]
        q = api(lang, action="query", prop="revisions", rvprop="content", rvslots="main",
                titles="|".join(batch), redirects=1).get("query", {})
        redirect = {x["from"]: x["to"] for x in q.get("normalized", []) + q.get("redirects", [])}
        pages = {p["title"]: p for p in q.get("pages", []) if p.get("revisions")}
        for t in batch:
            actual, seen = t, set()
            while actual in redirect and actual not in seen:
                seen.add(actual)
                actual = redirect[actual]
            if actual in pages:
                out[t] = (actual, pages[actual]["revisions"][0]["slots"]["main"]["content"])
    return out


def club_pages(a):
    """Titles of the season pages of English women’s clubs, found by search."""
    s, titles = season_label(a), set()
    for word in ("W.F.C.", "Women", "L.F.C.", "Lionesses"):
        d = api(action="query", list="search", srlimit=50, srnamespace=0,
                srsearch=f'intitle:"{s}" intitle:season intitle:"{word}" "Women\'s Super League"')
        titles |= {x["title"] for x in d.get("query", {}).get("search", [])}
    return sorted(t for t in titles if t.startswith(s) and CLUB.search(t))


def write(path, title, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(title + "\n" + text, encoding="utf-8")


def main():
    for a in SEASONS:
        league = texts([t.format(s=season_label(a)) for t in TITLES])
        if league:
            title, text = max(league.values(), key=lambda x: x[1].count("| match_"))
            write(FOLDER / "leagues" / "England" / f"{a}.txt", title, text)
        clubs = texts(club_pages(a))
        for title, text in clubs.values():
            write(FOLDER / "clubs" / str(a) / (re.sub(r"[^A-Za-z0-9]+", "_", title) + ".txt"), title, text)
        print(f"{season_label(a)}: league page {'found' if league else 'missing'}, {len(clubs)} club pages")


if __name__ == "__main__":
    main()
