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


def _strip_external_links(html: str, site: str) -> str:
    def repl(m):
        href = m.group(1)
        if href.startswith("/") and not href.startswith("//") or href.startswith(site) or href.startswith("#"):
            return m.group(0)
        return m.group(2)
    return re.sub(r'<a\s[^>]*href="([^"]*)"[^>]*>(.*?)</a>', repl, html, flags=re.S | re.I)


def _with_body_image(body: str, fig: str) -> str:
    """Фото внутри текста — перед вторым h2, иначе после второго абзаца, иначе в конец."""
    if not fig:
        return body
    h2 = [m.start() for m in re.finditer(r"<h2[\s>]", body)]
    if len(h2) >= 2:
        return body[:h2[1]] + fig + body[h2[1]:]
    ps = [m.end() for m in re.finditer(r"</p>", body)]
    if len(ps) >= 2:
        return body[:ps[1]] + fig + body[ps[1]:]
    return body + fig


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
        if item.get("body_image") and not (OUT / item["body_image"].lstrip("/")).is_file():
            item.pop("body_image")
        item["body_html"] = _strip_external_links(item["body_html"], SITE)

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
                "author": {"@id": SITE + "/#person"},
                "publisher": {"@id": SITE + "/#person"},
                "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + path},
            },
            PERSON,
        ]
        # source_url нужен только для проверки фактов: на сайт он не выводится, даже в разметку
        body_fig = ""
        if item.get("body_image"):
            bi = item["body_image"]
            bw, bh = _img_size(bi)
            b_alt = item.get("body_image_alt") or h1
            b_cap = item.get("body_image_caption") or ""
            schema[1]["image"].append({"@type": "ImageObject", "url": SITE + bi, "width": bw, "height": bh,
                                       "caption": b_cap or b_alt})
            body_fig = (f'\n<figure class="figure"><img src="{bi}" alt="{esc_attr(b_alt)}" '
                        f'title="{esc_attr(item.get("body_image_title") or b_alt)}" width="{bw}" height="{bh}" '
                        f'loading="lazy" decoding="async">'
                        + (f"<figcaption>{escape(b_cap)}</figcaption>" if b_cap else "") + "</figure>\n")

        extra = (
            rss_link
            + f'\n<meta property="og:image:width" content="{cw}">'
            + f'\n<meta property="og:image:height" content="{ch}">'
            + f'\n<meta property="og:image:alt" content="{esc_attr(cover_alt)}">'
            + f'\n<meta property="article:published_time" content="{_iso(date_iso)}">'
            + '\n<meta property="article:section" content="Новости ИИ">'
            + '\n<meta property="article:author" content="Олег Вальд">'
        )

        figcap = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""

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
            + _with_body_image(item["body_html"], body_fig)
            + "\n"
            + author_box()
            + '\n <div class="cta" style="margin-bottom:0">'
              '<div><h2>Нужен ИИ-ролик, аватар или бот?</h2>'
              '<p>Напишите в Telegram — пришлю расчёт в течение дня.</p></div>'
              f'<a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a></div>'
            + "\n</article>\n"
            + FOOTER
        )
        (OUT / "news" / f"{slug}.html").write_text(html, encoding="utf-8")
        imgs = [{"loc": SITE + cover, "title": cover_title, "caption": caption or cover_alt}]
        if item.get("body_image"):
            imgs.append({"loc": SITE + item["body_image"],
                         "title": item.get("body_image_title") or item.get("body_image_alt") or h1,
                         "caption": item.get("body_image_caption") or item.get("body_image_alt") or h1})
        sitemap.append({"loc": SITE + path, "lastmod": date_iso, "images": imgs})

    # Sitemap для Google Новостей: только новости за последние 2 дня (требование Google)
    from datetime import date as _date, timedelta as _td
    from xml.sax.saxutils import escape as _x
    _fresh = (_date.today() - _td(days=2)).isoformat()
    _nm = []
    for it in items:
        d = (it.get("date") or "")[:10]
        if d and d >= _fresh:
            _nm.append(f"  <url><loc>{SITE}/news/{it['slug']}.html</loc><news:news>"
                       f"<news:publication><news:name>wald-ai.ru</news:name><news:language>ru</news:language></news:publication>"
                       f"<news:publication_date>{d}T07:00:00+03:00</news:publication_date>"
                       f"<news:title>{_x(it.get('title') or it.get('h1') or '')}</news:title></news:news></url>")
    (OUT / "news-sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n' + "\n".join(_nm) + "\n</urlset>\n",
        encoding="utf-8")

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
        rss.append(
            "  <item>\n"
            f"   <title>{xml_escape(it['h1'])}</title>\n"
            f"   <link>{link}</link>\n"
            f'   <guid isPermaLink="true">{link}</guid>\n'
            f"   <pubDate>{format_datetime(dt)}</pubDate>\n"
            f"   <author>Олег Вальд</author>\n"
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
        dz_fig = ""
        if it.get("body_image"):
            dz_fig = (f'<figure><img src="{SITE}{_jpeg_copy(OUT, it["body_image"])}">'
                      f'<figcaption>{xml_escape(it.get("body_image_caption") or it.get("body_image_alt") or "")}'
                      "</figcaption></figure>")
        body = (f'<figure><img src="{SITE}{jpg}"><figcaption>{xml_escape(cap)}</figcaption></figure>'
                + _abs_links(_with_body_image(it["body_html"], dz_fig), SITE)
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
