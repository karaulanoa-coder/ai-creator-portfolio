"""Раздел «Новости ИИ» для wald-ai.ru: страницы новостей, разводящая с пагинацией, RSS.

Вызывается из build.py: NEWS_SITEMAP = news.build_news(globals()).
Новости лежат в src/news/*.json (их пишет sync_news.py из Google Таблицы).
"""
import json
import math
import re
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from html import escape
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

PER_PAGE = 18
MSK = timezone(timedelta(hours=3))
MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
             "августа", "сентября", "октября", "ноября", "декабря"]
FALLBACK_IMG = "/assets/img/og-cover.jpg"
LIST_PATHS = ("news.html",)  # плюс news-page-N.html


def format_date_ru(date_iso: str) -> str:
    dt = datetime.strptime(date_iso[:10], "%Y-%m-%d")
    return f"{dt.day} {MONTHS_RU[dt.month - 1]} {dt.year}"


def load_news(src_dir: Path) -> list:
    news_dir = src_dir / "news"
    items = []
    for f in sorted(news_dir.glob("*.json")) if news_dir.exists() else []:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # битый файл не должен ронять сборку всего сайта
            print(f"[news] пропуск {f.name}: {e}")
            continue
        if data.get("slug") and data.get("h1") and data.get("body_html"):
            items.append(data)
        else:
            print(f"[news] пропуск {f.name}: нет slug, h1 или body_html")
    items.sort(key=lambda x: (x.get("date", ""), x.get("slug", "")), reverse=True)
    return items


def _read_minutes(body_html: str) -> int:
    text = re.sub(r"<[^>]+>", " ", body_html)
    return max(1, round(len(text) / 1000))


def _iso(date_iso: str) -> str:
    return f"{date_iso[:10]}T10:00:00+03:00"


def _abs_links(html: str, site: str) -> str:
    return re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{site}/', html)


def _jpeg_copy(out: Path, img: str) -> str:
    """Дзен не принимает WebP: рядом с обложкой кладём JPEG-копию."""
    if not img.endswith(".webp"):
        return img
    jpg = img[:-5] + ".jpg"
    target = out / jpg.lstrip("/")
    if not target.exists():
        from PIL import Image
        with Image.open(out / img.lstrip("/")) as im:
            im.convert("RGB").save(target, "JPEG", quality=86, progressive=True)
    return jpg


def build_news(g: dict) -> list:
    OUT: Path = g["OUT"]
    SITE, head, header, FOOTER = g["SITE"], g["head"], g["header"], g["FOOTER"]
    crumbs, breadcrumb_schema, esc_attr = g["crumbs"], g["breadcrumb_schema"], g["esc_attr"]
    _img_size, author_box, PERSON = g["_img_size"], g["author_box"], g["PERSON"]
    TG, ICON, CTA = g["TG"], g["ICON"], g["CTA"]

    items = load_news(Path(__file__).resolve().parent)
    if not items:
        return []

    (OUT / "news").mkdir(parents=True, exist_ok=True)
    rss_link = (f'\n<link rel="alternate" type="application/rss+xml" '
                f'title="Новости ИИ — wald-ai.ru" href="{SITE}/news-rss.xml">')
    sitemap = []

    for item in items:
        if not (OUT / (item.get("image") or "").lstrip("/")).is_file():
            item["image"] = FALLBACK_IMG

    # 1. Страницы новостей /news/<slug>.html
    for item in items:
        slug, h1 = item["slug"], item["h1"]
        path = f"/news/{slug}.html"
        date_iso = item.get("date", "")[:10]
        title = item.get("title") or h1
        full_title = title if len(title) > 46 else f"{title} | Олег Вальд"
        desc = item.get("description") or item.get("excerpt", "")
        cover = item["image"]
        cover_alt = item.get("image_alt") or h1
        cover_title = item.get("image_title") or cover_alt
        caption = item.get("image_caption") or ""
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
                "image": [{"@type": "ImageObject", "url": SITE + cover, "width": cw, "height": ch,
                           "caption": caption or cover_alt}],
                "datePublished": _iso(date_iso),
                "dateModified": _iso(item.get("modified", date_iso)),
                "inLanguage": "ru-RU",
                "articleSection": "Новости ИИ",
                "keywords": ", ".join(tags),
                "author": {"@id": SITE + "/#person"},
                "publisher": {"@id": SITE + "/#person"},
                "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + path},
            },
            PERSON,
        ]
        if item.get("source_url"):
            schema[1]["isBasedOn"] = item["source_url"]

        extra = (
            rss_link
            + f'\n<meta property="og:image:width" content="{cw}">'
            + f'\n<meta property="og:image:height" content="{ch}">'
            + f'\n<meta property="og:image:alt" content="{esc_attr(cover_alt)}">'
            + f'\n<meta property="article:published_time" content="{_iso(date_iso)}">'
            + '\n<meta property="article:section" content="Новости ИИ">'
            + '\n<meta property="article:author" content="Олег Вальд">'
            + "".join(f'\n<meta property="article:tag" content="{esc_attr(t)}">' for t in tags)
        )

        figcap = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""
        source = ""
        if item.get("source_url"):
            source = (f'<p class="news-source">Источник: <a href="{esc_attr(item["source_url"])}" '
                      f'target="_blank" rel="noopener nofollow">{escape(item.get("source_name") or "первоисточник")}</a></p>')
        tags_html = f'<p class="news-tags">Темы: {escape(", ".join(tags))}</p>' if tags else ""

        html = (
            head(full_title, esc_attr(desc), path, og_type="article", image=cover, schema=schema, extra=extra)
            + header("news")
            + '<article class="article">\n '
            + crumbs([("Новости", "/news.html"), (escape(h1), None)])
            + f"\n <h1>{escape(h1)}</h1>"
            + f'\n <p class="meta"><span>Олег Вальд, AI-креатор</span>'
              f'<span><time datetime="{date_iso}">{format_date_ru(date_iso)}</time></span>'
              f'<span>чтение ~{_read_minutes(item["body_html"])} мин</span></p>'
            + f'\n <figure class="figure figure--cover"><img class="cover" src="{cover}" alt="{esc_attr(cover_alt)}" '
              f'title="{esc_attr(cover_title)}" width="{cw}" height="{ch}" fetchpriority="high">{figcap}</figure>\n'
            + item["body_html"]
            + f"\n{source}{tags_html}\n"
            + author_box()
            + '\n <div class="cta" style="margin-bottom:0">'
              '<div><h2>Нужен ИИ-ролик, аватар или бот?</h2>'
              '<p>Напишите в Telegram — пришлю расчёт в течение дня.</p></div>'
              f'<a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a></div>'
            + "\n</article>\n"
            + FOOTER
        )
        (OUT / "news" / f"{slug}.html").write_text(html, encoding="utf-8")
        sitemap.append({"loc": SITE + path, "lastmod": date_iso, "images": [
            {"loc": SITE + cover, "title": cover_title, "caption": caption or cover_alt}]})

    # 2. Разводящая /news.html и /news-page-N.html
    total = max(1, math.ceil(len(items) / PER_PAGE))
    desc_list = ("Новости нейросетей и ИИ каждый день простым языком: релизы, ИИ-видео, "
                 "агенты и что это меняет для бизнеса. Коротко, без воды, со ссылкой на источник.")
    for n in range(1, total + 1):
        chunk = items[(n - 1) * PER_PAGE: n * PER_PAGE]
        page_path = "/news.html" if n == 1 else f"/news-page-{n}.html"
        page_title = ("Новости ИИ и нейросетей каждый день | Олег Вальд" if n == 1
                      else f"Новости ИИ и нейросетей — страница {n} | Олег Вальд")
        cards = []
        for i, it in enumerate(chunk):
            w, h = _img_size(it["image"])
            alt = it.get("image_alt") or it["h1"]
            load = 'loading="eager"' if (n == 1 and i < 2) else 'loading="lazy" decoding="async"'
            cards.append(
                f'   <a class="post" href="/news/{it["slug"]}.html"><div class="post__img">'
                f'<img src="{it["image"]}" {load} alt="{esc_attr(alt)}" title="{esc_attr(it.get("image_title") or alt)}" '
                f'width="{w}" height="{h}"></div><div class="post__body">'
                f'<span class="post__date">{format_date_ru(it["date"])}</span>'
                f'<h3>{escape(it["h1"])}</h3><p>{escape(it.get("excerpt", ""))}</p></div></a>')
        pager = ""
        if total > 1:
            links = []
            for p in range(1, total + 1):
                href = "/news.html" if p == 1 else f"/news-page-{p}.html"
                links.append(f'<span aria-current="page">{p}</span>' if p == n else f'<a href="{href}">{p}</a>')
            pager = '\n  <nav class="pager" aria-label="Страницы новостей">' + "".join(links) + "</nav>"
        extra = rss_link
        if n > 1:
            extra += f'\n<link rel="prev" href="{SITE}{"/news.html" if n == 2 else f"/news-page-{n-1}.html"}">'
        if n < total:
            extra += f'\n<link rel="next" href="{SITE}/news-page-{n+1}.html">'
        schema = [breadcrumb_schema([("Новости", "/news.html")]),
                  {"@type": "CollectionPage", "name": "Новости ИИ и нейросетей", "url": SITE + page_path,
                   "inLanguage": "ru-RU",
                   "mainEntity": {"@type": "ItemList", "itemListElement": [
                       {"@type": "ListItem", "position": (n - 1) * PER_PAGE + i + 1,
                        "url": f'{SITE}/news/{it["slug"]}.html'} for i, it in enumerate(chunk)]}},
                  PERSON]
        html = (
            head(page_title, desc_list, page_path, schema=schema, extra=extra)
            + header("news")
            + f'<div class="page-hero"><div class="wrap">{crumbs([("Новости", None)])}\n'
            + ' <h1>Новости ИИ и нейросетей</h1>\n'
            + ' <p class="section__lead" style="margin:0">Главное из мира нейросетей каждый день: '
              'коротко, простым языком и со ссылкой на источник.</p>\n</div></div>\n'
            + '<section class="section">\n <div class="wrap">\n  <div class="posts">\n'
            + "\n".join(cards) + "\n  </div>" + pager + "\n </div>\n</section>\n"
            + FOOTER
        )
        (OUT / page_path.lstrip("/")).write_text(html, encoding="utf-8")
        sitemap.append({"loc": SITE + page_path, "lastmod": items[0]["date"][:10], "images": []})

    # 3. RSS /news-rss.xml
    rss = []
    for it in items[:50]:
        link = f'{SITE}/news/{it["slug"]}.html'
        dt = datetime.strptime(it["date"][:10], "%Y-%m-%d").replace(hour=10, tzinfo=MSK)
        img = it["image"]
        size = (OUT / img.lstrip("/")).stat().st_size
        mime = "image/webp" if img.endswith(".webp") else "image/jpeg"
        w, h = _img_size(img)
        cats = it.get("tags") or []
        if isinstance(cats, str):
            cats = [t.strip() for t in cats.split(",") if t.strip()]
        rss.append(
            "  <item>\n"
            f"   <title>{xml_escape(it['h1'])}</title>\n"
            f"   <link>{link}</link>\n"
            f'   <guid isPermaLink="true">{link}</guid>\n'
            f"   <pubDate>{format_datetime(dt)}</pubDate>\n"
            f"   <author>Олег Вальд</author>\n"
            + "".join(f"   <category>{xml_escape(c)}</category>\n" for c in cats)
            + f"   <description>{xml_escape(it.get('excerpt') or it.get('description', ''))}</description>\n"
            f"   <content:encoded><![CDATA[{_abs_links(it['body_html'], SITE).replace(']]>', ']]&gt;')}]]></content:encoded>\n"
            f'   <enclosure url="{SITE}{img}" type="{mime}" length="{size}"/>\n'
            f'   <media:content url="{SITE}{img}" medium="image" type="{mime}" width="{w}" height="{h}"/>\n'
            "  </item>"
        )
    last = datetime.strptime(items[0]["date"][:10], "%Y-%m-%d").replace(hour=10, tzinfo=MSK)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:media="http://search.yahoo.com/mrss/" xmlns:content="http://purl.org/rss/1.0/modules/content/">\n'
        "<channel>\n"
        "  <title>Новости ИИ и нейросетей — wald-ai.ru</title>\n"
        f"  <link>{SITE}/news.html</link>\n"
        "  <description>Новости нейросетей и ИИ простым языком: что вышло и что это меняет для бизнеса.</description>\n"
        "  <language>ru</language>\n"
        f"  <lastBuildDate>{format_datetime(last)}</lastBuildDate>\n"
        f'  <atom:link href="{SITE}/news-rss.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(rss)
        + "\n</channel>\n</rss>\n"
    )
    (OUT / "news-rss.xml").write_text(xml, encoding="utf-8")

    # 4. Лента для Дзена /dzen-rss.xml (формат dzen.ru/help/ru/website/rss-modify.html):
    # JPEG-обложки, полный текст с figure, категории format-article/index/comment-all.
    # При первом подключении Дзен требует ≥10 материалов, дальше — свежие за 2–3 дня.
    dz = []
    for it in items[:10]:
        link = f'{SITE}/news/{it["slug"]}.html'
        dt = datetime.strptime(it["date"][:10], "%Y-%m-%d").replace(hour=10, tzinfo=MSK)
        jpg = _jpeg_copy(OUT, it["image"])
        cap = it.get("image_caption") or it.get("image_alt") or ""
        src = ""
        if it.get("source_url"):
            src = (f'<p>Источник: <a href="{xml_escape(it["source_url"])}">'
                   f'{xml_escape(it.get("source_name") or "первоисточник")}</a></p>')
        body = (f'<figure><img src="{SITE}{jpg}"><figcaption>{xml_escape(cap)}</figcaption></figure>'
                + _abs_links(it["body_html"], SITE) + src
                + f'<p>Оригинал новости: <a href="{link}">wald-ai.ru</a></p>')
        dz.append(
            "  <item>\n"
            f"   <title>{xml_escape(it['h1'])}</title>\n"
            f"   <link>{link}</link>\n"
            f"   <guid>{link}</guid>\n"
            f"   <pubDate>{format_datetime(dt)}</pubDate>\n"
            '   <media:rating scheme="urn:simple">nonadult</media:rating>\n'
            "   <category>format-article</category>\n"
            "   <category>index</category>\n"
            "   <category>comment-all</category>\n"
            f"   <description>{xml_escape(it.get('excerpt') or it.get('description', ''))}</description>\n"
            f'   <enclosure url="{SITE}{jpg}" type="image/jpeg"/>\n'
            f"   <content:encoded><![CDATA[{body.replace(']]>', ']]&gt;')}]]></content:encoded>\n"
            "  </item>"
        )
    (OUT / "dzen-rss.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" '
        'xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "<channel>\n"
        "  <title>Новости ИИ — Олег Вальд</title>\n"
        f"  <link>{SITE}/news.html</link>\n"
        "  <language>ru</language>\n"
        + "\n".join(dz) + "\n</channel>\n</rss>\n", encoding="utf-8")
    return sitemap
