"""Статьи, которые пишет Gemini, а проверяет и публикует Claude.

Порядок (подробно — src/gemini/ARTICLES_REVIEW.md):
1. Gemini раз в неделю заполняет строку листа Articles в Google Таблице
   «Новости wald-ai.ru — Автопостинг» и ставит status = ready.
2. Claude проверяет факты по source_urls и язык, правит, скачивает картинки и запускает
   tools/import_article.py — тот кладёт src/articles/<slug>.json и картинки в assets/img/articles/.
3. build.py собирает статью этим модулем, коммит в main, IndexNow уходит из Actions.

Формат src/articles/<slug>.json:
{slug, date, title, description, h1, excerpt, body_html, faq: [[q, a], ...], read,
 crumb, cover, cover_alt, images: [{src, alt, caption, after}], sources: [url], written_by, reviewed_by}
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ART_DIR = ROOT / "articles"
AI_NOTE = "Изображение создано нейросетью."
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
          "сентября", "октября", "ноября", "декабря"]


def date_ru(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def load():
    items = []
    for p in sorted(ART_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("status", "published") != "published":
            continue
        items.append(d)
    items.sort(key=lambda d: d["date"], reverse=True)
    return items


ITEMS = load()

POSTS_GEMINI = [dict(url=f"/{d['slug']}.html", img=d["cover"], date=date_ru(d["date"]), title=d["h1"],
                     text=d["excerpt"]) for d in ITEMS]


def register_figures():
    """Добавляет картинки статей в figures.FIGS — их вставляет build.add_figures."""
    import figures
    for d in ITEMS:
        figs = []
        for im in d.get("images", []):
            cap = im["caption"].rstrip()
            if AI_NOTE not in cap:
                cap = f"{cap} {AI_NOTE}"
            figs.append(dict(src=im["src"], after=im["after"], alt=im["alt"], cap=cap))
        figures.FIGS[f"/{d['slug']}.html"] = figs


def page_body(d):
    """Оформляет таблицы как в остальных статьях и выводит вопросы на страницу (в разметке FAQPage
    могут быть только вопросы, которые видит читатель)."""
    body = d["body_html"].replace("<table>", '<div class="table-wrap"><table class="compare">')
    body = body.replace("</table>", "</table></div>")
    if d.get("faq") and "Частые вопросы" not in body:
        body += "\n<h2>Частые вопросы</h2>\n" + "\n".join(
            f"<h3>{html.escape(q, quote=False)}</h3>\n<p>{html.escape(x, quote=False)}</p>" for q, x in d["faq"])
    return body


def build(g):
    a = g["article"]
    for d in ITEMS:
        faq = [tuple(x) for x in d.get("faq", [])] or None
        a(f"/{d['slug']}.html", d["title"], d["description"], d["h1"], d["date"], date_ru(d["date"]),
          d.get("modified", d["date"]), d["cover"], d["cover_alt"], page_body(d), faq=faq,
          read=d.get("read", ""), crumb=d.get("crumb", ""))
