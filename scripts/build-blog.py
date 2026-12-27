#!/usr/bin/env python3
"""
Bouwt de blog van vakantiehuishirondelle.nl uit content/blog/*.md:

  blog/index.html            overzicht
  blog/<bericht>/index.html  een pagina per bericht

en werkt alles bij wat naar de blog verwijst: het menu, het blok "Nieuw op de blog"
in de regiogids en sitemap.xml. Zonder gepubliceerde berichten blijft de blog
helemaal onzichtbaar.

Eenmalig nodig:  pip install markdown

  python3 scripts/build-blog.py                 # publiceert berichten zonder 'concept: ja'
  python3 scripts/build-blog.py --preview DIR   # kopie van de site in DIR, met concepten

Uitleg over het schrijven van een bericht: content/blog/LEESMIJ.txt
"""
import importlib.util
import os
import re
import shutil
import sys
from html import escape

import markdown

from blog_posts import REPO, load_posts, nl_date

_spec = importlib.util.spec_from_file_location("build_regio", os.path.join(REPO, "scripts", "build-regio.py"))
regio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(regio)

BLOG = {
    "title": "Blog over de Baai van de Somme | Hirondelle",
    "h1": "Verhalen uit de Baai van de Somme",
    "description": "Verhalen en tips uit de Baai van de Somme en omgeving, van de eigenaren van Vakantiehuis Hirondelle in Bouillancourt.",
    "intro": "Wat we zelf meemaken rond het huis en aan de kust, met tips die je meteen kunt gebruiken.",
    "image": "@hub",
}
OVERVIEW = os.environ.get("BLOG_OVERZICHT", "tegels")


def photo(value):
    """'@seals' = foto uit de regiogids, 'strand.webp' = images/blog/strand.webp."""
    return value if value.startswith("@") else f"images/blog/{value}"


def webp_size(path):
    """Breedte en hoogte van een WebP, zodat de pagina niet verspringt tijdens het laden."""
    with open(path, "rb") as f:
        b = f.read(30)
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise SystemExit(f"{path}: geen WebP, maak de foto eerst klaar met scripts/blog-foto.mjs")
    kind = b[12:16]
    if kind == b"VP8X":
        return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    if kind == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def figure(alt, name, caption):
    path = os.path.join(REPO, "images", "blog", name)
    if not os.path.exists(path):
        raise SystemExit(f"Foto niet gevonden: images/blog/{name}")
    w, h = webp_size(path)
    text = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""
    return (f'<figure class="blog-fig"><img src="../../images/blog/{name}" alt="{escape(alt)}" loading="lazy" '
            f'width="{w}" height="{h}">{text}</figure>')


def body_html(text):
    text = re.sub(r'^!\[([^\]]*)\]\(([\w.-]+)(?:\s+"([^"]*)")?\)\s*$',
                  lambda m: figure(m[1], m[2], m[3]), text, flags=re.M)
    return regio.render_body(markdown.markdown(text, extensions=["tables"]))


def badge(p):
    return ('<span class="self-start rounded-full bg-clay-100 border border-clay-300 px-2.5 py-0.5 text-xs '
            'font-medium text-clay-900">Concept</span>') if p["concept"] else ""


def thumb(p, cls):
    image = photo(p["foto"])
    return (f'<img src="{regio.img_src(image, "../")}" alt="{escape(regio.img_alt(image, p.get("foto_alt", "")))}" '
            f'loading="lazy" width="600" height="400" class="w-full object-cover transition-transform duration-300 '
            f'group-hover:scale-105 {cls}">')


def when(p):
    return f'<time datetime="{p["datum"]}" class="text-sm text-muted">{nl_date(p["datum"])}</time>'


MORE = '<span class="mt-5 text-sm font-medium text-ink inline-flex items-center gap-2">Lees verder <i class="fa-solid fa-arrow-right text-xs"></i></span>'


def overview_tiles(posts):
    first, rest = posts[0], posts[1:]
    html = f"""
        <a href="{first['slug']}/" class="group grid md:grid-cols-2 bg-white border border-border rounded-xl overflow-hidden hover:shadow-md transition-shadow">
          <div class="overflow-hidden">{thumb(first, 'h-full aspect-[3/2] md:min-h-[340px]')}</div>
          <div class="p-6 md:p-10 flex flex-col justify-center gap-3">
            {badge(first)}{when(first)}
            <h2 class="font-serif text-3xl md:text-4xl leading-snug group-hover:text-clay-700">{escape(first['titel'])}</h2>
            <p class="text-muted leading-relaxed">{escape(first['beschrijving'])}</p>
            {MORE}
          </div>
        </a>"""
    cards = "".join(f"""
          <a href="{p['slug']}/" class="group flex flex-col bg-white border border-border rounded-xl overflow-hidden hover:shadow-md transition-shadow">
            <div class="overflow-hidden">{thumb(p, 'aspect-[5/3]')}</div>
            <div class="p-6 flex flex-col flex-1 gap-2">
              {badge(p)}{when(p)}
              <h2 class="font-serif text-2xl leading-snug group-hover:text-clay-700">{escape(p['titel'])}</h2>
              <p class="text-sm text-muted leading-relaxed flex-1">{escape(p['beschrijving'])}</p>
              {MORE}
            </div>
          </a>""" for p in rest)
    return html + (f'\n        <div class="grid grid-cols-1 sm:grid-cols-2 gap-6 mt-6">{cards}\n        </div>' if rest else "")


def overview_list(posts):
    rows = "".join(f"""
          <li class="border-t border-border">
            <a href="{p['slug']}/" class="group grid grid-cols-[minmax(0,1fr)_104px] md:grid-cols-[150px_minmax(0,1fr)_240px] gap-x-6 md:gap-x-10 gap-y-2 py-8 md:py-10 items-start">
              <div class="col-span-2 md:col-span-1 flex md:flex-col items-center md:items-start gap-3 md:pt-2">{when(p)}{badge(p)}</div>
              <div>
                <h2 class="font-serif text-2xl md:text-4xl leading-snug mb-2 group-hover:text-clay-700">{escape(p['titel'])}</h2>
                <p class="text-sm md:text-base text-muted leading-relaxed">{escape(p['beschrijving'])}</p>
              </div>
              <div class="overflow-hidden rounded-lg">{thumb(p, 'aspect-square md:aspect-[3/2]')}</div>
            </a>
          </li>""" for p in posts)
    return f'\n        <ul class="border-b border-border">{rows}\n        </ul>'


def overview_main(posts):
    items = (overview_list if OVERVIEW == "lijst" else overview_tiles)(posts)
    return f"""
    <section class="section !pt-10">
      <div class="container-page">
        <p class="text-lg md:text-xl text-muted max-w-3xl mb-12 leading-relaxed">{BLOG['intro']}</p>{items}
      </div>
    </section>
"""


def post_main(p, posts):
    others = [o for o in posts if o is not p][:4]
    more = ""
    if others:
        links = "".join(f'<li><a href="../{o["slug"]}/" class="text-ink hover:text-clay-700 font-medium">{escape(o["titel"])}</a></li>'
                        for o in others)
        more = f'<p class="overline mb-3">Meer op de blog</p>\n          <ul class="space-y-2 text-sm mb-6">{links}</ul>\n          '
    guide = "".join(f'<li><a href="../../regio/{a["slug"]}/" class="text-ink hover:text-clay-700 font-medium">{a["card_title"]}</a></li>'
                    for a in regio.ARTICLES)
    updated = (f'\n          <p class="text-xs text-muted mt-10">Bijgewerkt op {nl_date(p["bijgewerkt"])}.</p>'
               if p.get("bijgewerkt") else "")
    return f"""
    <section class="section !pt-10">
      <div class="container-page grid lg:grid-cols-[minmax(0,1fr)_260px] gap-12 lg:gap-16">
        <article class="prose-regio max-w-[68ch]">
          <p class="lead">{escape(p['beschrijving'])}</p>
{body_html(p['body'])}{updated}
        </article>
        <aside class="lg:sticky lg:top-28 self-start bg-white border border-border rounded-xl p-6">
          {more}<p class="overline mb-3">Uit de regiogids</p>
          <ul class="space-y-2 text-sm">{guide}</ul>
          <a href="../" class="mt-5 inline-flex items-center gap-2 text-sm text-muted hover:text-clay-700"><i class="fa-solid fa-arrow-left text-xs"></i> Alle berichten</a>
        </aside>
      </div>
    </section>
"""


def fill(path, blocks):
    """Vult de stukken tussen <!-- blog:naam --> en <!-- /blog:naam -->."""
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    for name, content in blocks.items():
        text, n = re.subn(rf"(<!-- blog:{name} -->).*?(<!-- /blog:{name} -->)",
                          lambda m: m[1] + content + m[2], text, flags=re.S)
        if n != 1:
            raise SystemExit(f"{path}: markering blog:{name} niet gevonden")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def sitemap_url(loc, lastmod, priority):
    return (f"\n  <url>\n    <loc>{regio.SITE}/{loc}</loc>\n    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n    <priority>{priority}</priority>\n  </url>")


def build(root, posts):
    regio.BLOG_POSTS = posts
    regio.build(root, explicit_index=False)

    # Eerst alles weghalen wat niet meer gepubliceerd is.
    shutil.rmtree(os.path.join(root, "blog"), ignore_errors=True)
    if posts:
        regio.write_page(os.path.join(root, "blog", "index.html"), regio.page(
            depth=1, slug_path="blog/", title=BLOG["title"], h1=BLOG["h1"], overline="Blog",
            description=BLOG["description"], image=BLOG["image"], image_alt="",
            main_html=overview_main(posts), breadcrumb=[("Home", ""), ("Blog", "blog/")],
            explicit_index=False, section="blog"))
    for p in posts:
        modified = p.get("bijgewerkt") or p["datum"]
        ld = {"@type": "BlogPosting", "headline": p["titel"], "description": p["beschrijving"],
              "datePublished": p["datum"], "dateModified": modified}
        if p.get("auteur"):
            ld["author"] = {"@type": "Person", "name": p["auteur"]}
        by = f" · {escape(p['auteur'])}" if p.get("auteur") else ""
        draft = "Concept · " if p["concept"] else ""
        title = escape(p["titel"])
        regio.write_page(os.path.join(root, "blog", p["slug"], "index.html"), regio.page(
            depth=2, slug_path=f"blog/{p['slug']}/", title=escape(p.get("seo_titel") or f"{p['titel']} | Hirondelle"),
            h1=title, overline=f"{draft}Blog · {nl_date(p['datum'])}{by}", description=escape(p["beschrijving"]),
            image=photo(p["foto"]), image_alt=escape(p.get("foto_alt", "")), main_html=post_main(p, posts),
            breadcrumb=[("Home", ""), ("Blog", "blog/"), (title, f"blog/{p['slug']}/")],
            explicit_index=False, article=True, section="blog", article_ld=ld))

    nav = '<a href="blog/" class="nav-link">Blog</a>' if posts else ""
    mobile = ('<a href="blog/" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Blog</a>'
              if posts else "")
    fill(os.path.join(root, "index.html"), {"nav": nav, "mobiel": mobile})
    dates = [p.get("bijgewerkt") or p["datum"] for p in posts]
    urls = "".join([sitemap_url("blog/", max(dates), "0.6")] +
                   [sitemap_url(f"blog/{p['slug']}/", d, "0.7") for p, d in zip(posts, dates)]) if posts else ""
    fill(os.path.join(root, "sitemap.xml"), {"urls": urls + "\n  " if urls else ""})
    print(f"{len(posts)} blogbericht(en)")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--preview":
        target = os.path.abspath(sys.argv[2])
        shutil.copytree(REPO, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "node_modules"))
        build(target, load_posts(drafts=True))
    elif len(sys.argv) == 1:
        build(REPO, load_posts())
    else:
        raise SystemExit(__doc__)
