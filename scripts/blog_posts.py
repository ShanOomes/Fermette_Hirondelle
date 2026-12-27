"""Leest de blogberichten uit content/blog/*.md. Gebruikt door build-blog.py en build-regio.py.

Bestandsnaam = webadres: content/blog/zeehonden-kijken.md -> /blog/zeehonden-kijken/
"""
import os
import re
from datetime import date

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(REPO, "content", "blog")
MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
          "augustus", "september", "oktober", "november", "december"]
REQUIRED = ("titel", "beschrijving", "datum", "foto")
OPTIONAL = ("seo_titel", "foto_alt", "bijgewerkt", "auteur", "concept")


def nl_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def read_post(path):
    slug = os.path.splitext(os.path.basename(path))[0]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise SystemExit(f"{path}: gebruik in de bestandsnaam alleen kleine letters, cijfers en streepjes")
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit(f"{path}: het blok met titel en datum tussen twee regels --- ontbreekt")
    post = {"slug": slug, "body": m.group(2)}
    for line in m.group(1).splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        key = key.strip()
        if not sep or key not in REQUIRED + OPTIONAL:
            raise SystemExit(f"{path}: onbekende regel bovenaan: {line!r}")
        post[key] = value.strip()
    missing = [k for k in REQUIRED if not post.get(k)]
    if not post.get("foto", "").startswith("@") and not post.get("foto_alt"):
        missing.append("foto_alt")
    if missing:
        raise SystemExit(f"{path}: ontbreekt bovenaan: {', '.join(missing)}")
    if post.get("concept", "nee") not in ("ja", "nee"):
        raise SystemExit(f"{path}: concept moet ja of nee zijn")
    for key in ("datum", "bijgewerkt"):
        if post.get(key):
            try:
                date.fromisoformat(post[key])
            except ValueError:
                raise SystemExit(f"{path}: {key} moet eruitzien als 2027-01-31")
    post["concept"] = post.get("concept") == "ja"
    return post


def load_posts(drafts=False):
    """Alle berichten, nieuwste eerst. Concepten alleen als drafts=True."""
    if not os.path.isdir(CONTENT):
        return []
    posts = [read_post(os.path.join(CONTENT, n)) for n in sorted(os.listdir(CONTENT)) if n.endswith(".md")]
    return sorted((p for p in posts if drafts or not p["concept"]), key=lambda p: p["datum"], reverse=True)
