"""Reading Wikipedia source text: result grids and clubs’ match boxes.

Source: English Wikipedia, CC BY-SA 4.0 licence (fetched by scripts/study7_fetch.py).
"""
from __future__ import annotations

import re
from datetime import datetime

DASH = r"[-\u2013\u2212]"


def clean(v: str) -> str:
    """Strip references, comments, links and formatting; keep the displayed text."""
    v = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>", " ", v, flags=re.S)
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", v)
    v = re.sub(r"\{\{\s*(?:nowrap|nobold|small)\s*\|([^{}]*)\}\}", r"\1", v, flags=re.I)
    v = re.sub(r"\{\{[^{}]*\}\}|<[^>]+>|'''?|&nbsp;", " ", v)
    return re.sub(r"\s+", " ", v).strip()


def templates(text: str, pattern: str):
    """(position, content) of each {{pattern ...}} template, nested braces included."""
    for m in re.finditer(r"\{\{\s*(?:" + pattern + r")\b", text, flags=re.I):
        i, depth = m.start(), 0
        while i < len(text):
            if text.startswith("{{", i):
                depth += 1
                i += 2
            elif text.startswith("}}", i):
                depth -= 1
                i += 2
                if depth == 0:
                    yield m.start(), text[m.end():i - 2]
                    break
            else:
                i += 1


def fields(content: str) -> dict[str, str]:
    """“name = value” parameters of a template, without splitting inside links or nested templates."""
    chunks, depth, cur, i = [], 0, "", 0
    while i < len(content):
        two = content[i:i + 2]
        if two in ("{{", "[["):
            depth += 1
            cur += two
            i += 2
        elif two in ("}}", "]]"):
            depth -= 1
            cur += two
            i += 2
        elif content[i] == "|" and depth <= 0:
            chunks.append(cur)
            cur = ""
            i += 1
        else:
            cur += content[i]
            i += 1
    chunks.append(cur)
    out = {}
    for x in chunks:
        if "=" in x:
            k, v = x.split("=", 1)
            out[k.strip().lower()] = v.strip()
    return out


def grid(text: str) -> dict[tuple[str, str], tuple[int, int]]:
    """{(home code, away code): (goals, goals)} from the “Home \\ Away” grid."""
    out = {}
    for line in re.findall(r"\|\s*(match_[^\n]*)", text):
        for d, e, v in re.findall(r"match_([^_|=\s]+)_([^_|=\s]+)\s*=\s*((?:\[\[[^\]]*\]\]|\[https?:[^\]]*\]|[^|\n])*)", line):
            m = re.search(rf"(\d+)\s*{DASH}\s*(\d+)", clean(v))
            if m:
                out[(d, e)] = (int(m[1]), int(m[2]))
    return out


def section_title(text: str, pos: int) -> str:
    """Headings that contain the position, from the widest to the most precise."""
    stack = {}
    for m in re.finditer(r"^(=+)\s*(.*?)\s*\1\s*$", text[:pos], flags=re.M):
        n = len(m[1])
        stack = {k: v for k, v in stack.items() if k < n}
        stack[n] = clean(m[2])
    return " > ".join(stack[k] for k in sorted(stack))


def date(v: str):
    m = re.search(r"\{\{\s*(?:start date|dts)[^|]*\|(?:[^|}]*=[^|}]*\|)*(\d{4})\|(\d+)\|(\d+)", v, flags=re.I)
    if m:
        return datetime(int(m[1]), int(m[2]), int(m[3])).date()
    v = re.sub(r"^\w+day,?\s+", "", clean(v))
    for f in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d", "%B %d, %Y"):
        m = re.match(r"(\d{1,2} \w+ \d{4}|\d{4}-\d\d-\d\d|\w+ \d{1,2}, \d{4})", v)
        try:
            return datetime.strptime(m[1], f).date() if m else None
        except ValueError:
            continue
    return None


def matches(text: str) -> list[dict]:
    """Match boxes of a club page: date, teams, score, stadium, attendance, section."""
    out = []
    for pos, content in templates(text, r"football ?box(?: collapsible)?"):
        c = fields(content)
        s = re.search(rf"(\d+)\s*{DASH}\s*(\d+)", clean(c.get("score", "")))
        a = re.sub(r"[^\d]", "", (re.match(r"[\d,. ]+", clean(c.get("attendance", ""))) or [""])[0])
        out.append({"date": date(c.get("date", "")), "home": clean(c.get("team1", "")), "away": clean(c.get("team2", "")),
                    "home_goals": int(s[1]) if s else None, "away_goals": int(s[2]) if s else None,
                    "stadium": clean(c.get("stadium", "")), "attendance": int(a) if a else None,
                    "section": section_title(text, pos)})
    return out
