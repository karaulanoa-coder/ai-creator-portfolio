"""Генератор раздела «Новости ИИ» для wald-ai.ru (SEO + NewsArticle + RSS + пагинация)."""
import json
import math
from datetime import datetime
from email.utils import format_datetime
from html import escape
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

PER_PAGE = 18
MONTHS_RU = {
    1: "января", 2: "февраля", 3: "марта", 4: "апреля",
    5: "мая", 6: "июня", 7: "июля", 8: "августа",
    9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
}


def format_date_ru(date_iso: str) -> str:
    dt = datetime.strptime(date_iso[:10], "%Y-%m-%d")
    return f"{dt.day} {MONTHS_RU[dt.month]} {dt.year}"


def load_news(src_dir: Path) -> list[dict]:
    news_dir = src_dir / "news"
    if not news_dir.exists():
        return []
    items = []
    for f in sorted(news_dir.glob("*.json"), reverse=True):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if data.get("slug") and data.get("h1"):
                items.append(data)
        except Exception as e:
            print(f"[news] skip {f.name}: {e}")
    items.sort(key=lambda x: (x.get("date", ""), x.get("slug", "")), reverse=True)
    return items


def build_news(g: dict) -> list[dict]:
    """
    Вызывается из src/build.py:
        import news as news_mod
        NEWS_SITEMAP_ENTRIES = news_mod.build_news(globals())
    Возвращает список словарей {"loc": ..., "lastmod": ..., "image": ..., "image_title": ...}
    для включения в sitemap.xml.
    """
    OUT: Path = g["OUT"]
    SITE: str = g["SITE"]
    head = g["head"]
    header = g["header"]
    FOOTER: str = g["FOOTER"]
    crumbs = g["crumbs"]
    breadcrumb_schema = g["breadcrumb_schema"]
    esc_attr = g["esc_attr"]
    _img_size = g["_img_size"]
    author_box = g["author_box"]
    PERSON = g["PERSON"]
    TG = g["TG"]
    ICON = g["ICON"]
    CTA = g["CTA"]

    src_dir = Path(__file__).resolve().parent
    items = load_news(src_dir)
    if not items:
        return []

    news_out = OUT / "news"
    news_out.mkdir(parents=True, exist_ok=True)
    sitemap_entries = []

    rss_link_tag = f'<link rel="alternate" type="application/rss+xml" title="Новости ИИ — wald-ai.ru" href="{SITE}/news-rss.xml">'

    # 1. Страницы отдельных новостей: /news/<slug>.html
    for item in items:
        slug = item["slug"]
        path = f"/news/{slug}.html"
        date_iso = item.get("date", "2026-12-14")
        date_ru = format_date_ru(date_iso)
        title = item.get("title") or item["h1"]
        full_title = f"{title} | Новости ИИ — Олег Вальд"
        desc = item.get("description") or item.get("excerpt", "")
        h1 = item["h1"]
        cover = item.get("image") or "/assets/img/og.webp"
        cover_alt = item.get("image_alt") or h1
        cover_title = item.get("image_title") or cover_alt
        cover_caption = item.get("image_caption") or ""
        cw, ch = _img_size(cover)

        tags = item.get("tags") or []
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]

        schema = [
            breadcrumb_schema([("Новости", "/news.html"), (h1, path)]),
            {
                "@type": "NewsArticle",
                "headline": h1[:110],
                "description": desc,
                "image": {
                    "@type": "ImageObject",
                    "url": SITE + cover,
                    "width": cw,
                    "height": ch,
                    "caption": cover_caption or cover_alt,
                },
                "datePublished": f"{date_iso}T10:00:00+03:00",
                "dateModified": f"{date_iso}T10:00:00+03:00",
                "inLanguage": "ru-RU",
                "articleSection": "Новости ИИ",
                "keywords": ", ".join(tags),
                "author": {"@id": SITE + "/#person"},
                "publisher": {"@id": SITE + "/#person"},
                "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + path},
            },
            PERSON,
        ]

        extra = (
            f'<meta name="robots" content="index, follow, max-image-preview:large">'
            f'{rss_link_tag}'
            f'<meta property="og:image:width" content="{cw}">'
            f'<meta property="og:image:height" content="{ch}">'
            f'<meta property="og:image:alt" content="{esc_attr(cover_alt)}">'
            f'<meta property="article:published_time" content="{date_iso}T10:00:00+03:00">'
            f'<meta property="article:section" content="Новости ИИ">'
            f'<meta property="article:author" content="Олег Вальд">'
        )

        figcaption_html = f"<figcaption>{escape(cover_caption)}</figcaption>" if cover_caption else ""
        cover_html = (
            f'<figure class="figure" style="margin:20px 0 28px">'
            f'<img class="cover" src="{cover}" alt="{esc_attr(cover_alt)}" title="{esc_attr(cover_title)}" '
            f'width="{cw}" height="{ch}" fetchpriority="high">'
            f'{figcaption_html}'
            f'</figure>'
        )

        src_url = item.get("source_url", "")
        src_name = item.get("source_name") or "Первоисточник"
        source_html = (
            f'<p class="meta" style="margin-top:24px">Источник: '
            f'<a href="{esc_attr(src_url)}" target="_blank" rel="noopener nofollow">{escape(src_name)}</a></p>'
            if src_url else ""
        )

        tags_html = ""
        if tags:
            tags_html = '<p class="meta">Темы: ' + ", ".join(escape(t) for t in tags) + "</p>"

        html = (
            head(full_title, desc, path, og_type="article", image=cover, schema=schema, extra=extra)
            + header("news")
            + '<div class="wrap"><article class="article">'
            + crumbs([("Новости", "/news.html"), (h1, path)])
            + f"<h1>{escape(h1)}</h1>"
            + f'<p class="meta">Олег Вальд · <time datetime="{date_iso}">{date_ru}</time> · 2 мин чтения</p>'
            + cover_html
            + item.get("body_html", "")
            + source_html
            + tags_html
            + author_box()
            + f'<div class="cta" style="margin-bottom:0"><div><h2>Нужен ИИ-ролик, аватар или бот?</h2>'
              f'<p>Напишите в Telegram — прикину сроки и стоимость за один день.</p></div>'
              f'<a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a></div>'
            + "</article></div>"
            + FOOTER
        )
        (news_out / f"{slug}.html").write_text(html, encoding="utf-8")

        sitemap_entries.append({
            "loc": SITE + path,
            "lastmod": date_iso,
            "image": SITE + cover,
            "image_title": cover_title,
            "image_caption": cover_caption or cover_alt,
        })

    # 2. Разводящие страницы категории с пагинацией: /news.html, /news-page-2.html, ...
    total_pages = max(1, math.ceil(len(items) / PER_PAGE))
    for page_num in range(1, total_pages + 1):
        start = (page_num - 1) * PER_PAGE
        chunk = items[start:start + PER_PAGE]
        page_path = "/news.html" if page_num == 1 else f"/news-page-{page_num}.html"
        page_title = (
            "Новости ИИ и нейросетей — коротко и по делу | Олег Вальд"
            if page_num == 1
            else f"Новости ИИ и нейросетей — страница {page_num} | Олег Вальд"
        )
        page_desc = "Ежедневные новости мира нейросетей и ИИ простым языком: главные релизы, ИИ-видео, агенты и что это меняет на практике."

        cards_html = []
        for idx, item in enumerate(chunk):
            slug = item["slug"]
            url = f"/news/{slug}.html"
            img = item.get("image") or "/assets/img/og.webp"
            alt = item.get("image_alt") or item["h1"]
            ititle = item.get("image_title") or alt
            loading = 'loading="eager" fetchpriority="high"' if (page_num == 1 and idx < 2) else 'loading="lazy" decoding="async"'
            cards_html.append(
                f'<a class="post" href="{url}">'
                f'<div class="post__img"><img src="{img}" {loading} alt="{esc_attr(alt)}" title="{esc_attr(ititle)}" width="1200" height="675"></div>'
                f'<div class="post__body">'
                f'<span class="post__date">{format_date_ru(item.get("date", "2026-12-14"))}</span>'
                f'<h3>{escape(item["h1"])}</h3>'
                f'<p>{escape(item.get("excerpt", ""))}</p>'
                f'</div></a>'
            )

        pager_links = []
        if total_pages > 1:
            for p in range(1, total_pages + 1):
                href = "/news.html" if p == 1 else f"/news-page-{p}.html"
                active_style = ' style="font-weight:700;text-decoration:underline"' if p == page_num else ""
                pager_links.append(f'<a href="{href}"{active_style}>{p}</a>')
        pager_html = (
            '<nav aria-label="Страницы новостей" style="display:flex;gap:14px;justify-content:center;margin:32px 0">'
            + "".join(pager_links) + "</nav>"
            if pager_links else ""
        )

        extra_nav = f'<meta name="robots" content="index, follow, max-image-preview:large">{rss_link_tag}'
        if page_num > 1:
            prev_href = "/news.html" if page_num == 2 else f"/news-page-{page_num - 1}.html"
            extra_nav += f'<link rel="prev" href="{SITE}{prev_href}">'
        if page_num < total_pages:
            extra_nav += f'<link rel="next" href="{SITE}/news-page-{page_num + 1}.html">'

        list_schema = [
            breadcrumb_schema([("Новости", "/news.html")]),
            {
                "@type": "CollectionPage",
                "name": "Новости ИИ и нейросетей",
                "url": SITE + page_path,
                "inLanguage": "ru-RU",
            },
            PERSON,
        ]

        page_html = (
            head(page_title, page_desc, page_path, schema=list_schema, extra=extra_nav)
            + header("news")
            + '<div class="page-hero"><div class="wrap">'
            + crumbs([("Новости", "/news.html")])
            + "<h1>Новости ИИ и нейросетей</h1>"
            + '<p class="section__lead">Главное из мира нейросетей каждый день — коротко, живым языком и без воды.</p>'
            + "</div></div>"
            + '<section class="section"><div class="wrap"><div class="posts">'
            + "".join(cards_html)
            + "</div>"
            + pager_html
            + "</div></section>"
            + FOOTER
        )
        out_name = "news.html" if page_num == 1 else f"news-page-{page_num}.html"
        (OUT / out_name).write_text(page_html, encoding="utf-8")

        sitemap_entries.append({"loc": SITE + page_path, "lastmod": items[0].get("date", "2026-12-14")})

    # 3. RSS-лента для агрегаторов (Google News / Дзен / RSS-ридеры): /news-rss.xml
    rss_items = []
    for item in items[:50]:
        slug = item["slug"]
        link = f"{SITE}/news/{slug}.html"
        dt = datetime.strptime(item.get("date", "2026-12-14")[:10], "%Y-%m-%d")
        pub_date = format_datetime(dt.replace(hour=10, minute=0))
        img = SITE + (item.get("image") or "/assets/img/og.webp")
        rss_items.append(
            f"  <item>
"
            f"    <title>{xml_escape(item['h1'])}</title>
"
            f"    <link>{link}</link>
"
            f"    <guid isPermaLink="true">{link}</guid>
"
            f"    <pubDate>{pub_date}</pubDate>
"
            f"    <description>{xml_escape(item.get('excerpt') or item.get('description', ''))}</description>
"
            f"    <enclosure url="{img}" type="image/webp" length="0"/>
"
            f"    <media:content url="{img}" medium="image" width="1200" height="675"/>
"
            f"  </item>"
        )

    rss_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>
'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">
'
        '<channel>
'
        '  <title>Новости ИИ и нейросетей — wald-ai.ru</title>
'
        f'  <link>{SITE}/news.html</link>
'
        '  <description>Свежие новости мира искусственного интеллекта и нейросетей простым языком.</description>
'
        '  <language>ru</language>
'
        f'  <atom:link href="{SITE}/news-rss.xml" rel="self" type="application/rss+xml"/>
'
        + "
".join(rss_items)
        + "
</channel>
</rss>
"
    )
    (OUT / "news-rss.xml").write_text(rss_xml, encoding="utf-8")

    return sitemap_entries
