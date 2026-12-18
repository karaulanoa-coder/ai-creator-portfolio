"""Импорт проверенной статьи Gemini в сайт.

  python3 src/tools/import_article.py row.json --cover cover.png --img img1.png --img img2.png [--check]

row.json — строка листа Articles (ключи как в шапке листа) после правок Claude.
Картинки — уже скачанные файлы (через коннектор Google Диска или по прямой ссылке).
--check — только проверить, ничего не записывать.

Что делает: проверяет поля и текст, режет обложку в 1200×675 JPG, картинки в тексте — WebP
шириной 1200, пишет src/articles/<slug>.json. Ошибки — выход 1, предупреждения — просто печать.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "src" / "articles"
IMG = ROOT / "assets" / "img" / "articles"
ALLOWED = {"p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "table", "thead", "tbody", "tr", "th", "td", "br"}
STAMPS = ["в эпоху", "революцион", "не просто", "давайте разберёмся", "давайте разберемся", "уникальн", "погрузимся",
          "играет ключевую роль", "открывает новые горизонты", "стоит отметить", "важно понимать", "представьте",
          "вы когда-нибудь", "в современном мире", "в мире, где", "неотъемлем", "широкий спектр", "является одним из",
          "в заключение", "подводя итог", "таким образом", "кардинально", "беспрецедент", "инновационн",
          "мощный инструмент", "game changer", "не секрет", "ни для кого не секрет"]


def crop(src, w, h):
    im = Image.open(src).convert("RGB")
    iw, ih = im.size
    if iw / ih > w / h:
        nw = round(ih * w / h); im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
    else:
        nh = round(iw * h / w); im = im.crop((0, (ih - nh) // 2, iw, (ih - nh) // 2 + nh))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("row")
    ap.add_argument("--cover", required=True)
    ap.add_argument("--img", action="append", default=[])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    r = json.loads(Path(a.row).read_text(encoding="utf-8"))
    err, warn = [], []

    slug = r.get("slug", "").strip()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+){2,7}", slug):
        err.append(f"slug «{slug}»: нужно 3–8 слов латиницей через дефис")
    if (ROOT / f"{slug}.html").exists() and not (ART / f"{slug}.json").exists():
        err.append(f"страница /{slug}.html уже есть на сайте")
    for k in ["date", "title", "description", "h1", "excerpt", "body_html", "cover_alt", "source_urls"]:
        if not str(r.get(k, "")).strip():
            err.append(f"пустое поле {k}")
    if len(r.get("title", "")) > 62:
        warn.append(f"title {len(r['title'])} знаков, лучше до 60")
    if not 130 <= len(r.get("description", "")) <= 165:
        warn.append(f"description {len(r.get('description', ''))} знаков, нужно 140–160")

    body = r.get("body_html", "")
    tags = set(t.lower() for t in re.findall(r"</?([a-zA-Z0-9]+)", body))
    if tags - ALLOWED:
        err.append(f"лишние теги: {sorted(tags - ALLOWED)}")
    for href in re.findall(r'href="([^"]*)"', body):
        if not href.startswith("/"):
            err.append(f"внешняя ссылка в тексте: {href}")
        elif not (ROOT / href.lstrip("/").split("#")[0]).exists():
            err.append(f"ссылка на несуществующую страницу: {href}")
    if not re.search(r'href="/', body):
        warn.append("нет ни одной внутренней ссылки")
    h2 = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
    if len(h2) < 3:
        warn.append(f"подзаголовков h2: {len(h2)}, для статьи мало")
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    n = len(re.sub(r"\s+", " ", text).strip())
    if not 5000 <= n <= 14000:
        warn.append(f"длина текста {n} знаков, ориентир 6 000–12 000")
    low = text.lower()
    for st in STAMPS:
        if st in low:
            warn.append(f"штамп: «{st}»")
    if re.search(r"#[A-Za-zА-Яа-я]", text):
        err.append("хэштег в тексте")
    if re.search(r"источник:|по данным издания|как сообщает", low):
        err.append("упоминание источника в тексте")
    if re.search(r"<ul>|<ol>", body.strip()[-200:]):
        warn.append("текст заканчивается списком")

    imgs_meta = r.get("images", [])
    if len(a.img) != len(imgs_meta):
        err.append(f"картинок в тексте {len(a.img)}, а описаний в row.images {len(imgs_meta)}")
    for im in imgs_meta:
        if not any(h.startswith(im.get("after", "@@")) for h in h2):
            err.append(f"картинка «{im.get('alt', '')[:40]}»: нет h2, начинающегося с «{im.get('after')}»")
        for k in ("alt", "caption", "after"):
            if not im.get(k):
                err.append(f"у картинки пустое поле {k}")

    for m in warn:
        print("ПРЕДУПРЕЖДЕНИЕ:", m)
    for m in err:
        print("ОШИБКА:", m)
    if err:
        sys.exit(1)
    if a.check:
        print("Проверка пройдена.")
        return

    IMG.mkdir(parents=True, exist_ok=True)
    crop(a.cover, 1200, 675).save(IMG / f"{slug}-cover.jpg", "JPEG", quality=85, optimize=True, progressive=True)
    images = []
    for i, (path, im) in enumerate(zip(a.img, imgs_meta), 1):
        pic = Image.open(path).convert("RGB")
        if pic.width > 1200:
            pic = pic.resize((1200, round(pic.height * 1200 / pic.width)), Image.Resampling.LANCZOS)
        pic.save(IMG / f"{slug}-{i}.webp", "WEBP", quality=82, method=6)
        images.append(dict(src=f"/assets/img/articles/{slug}-{i}.webp", alt=im["alt"], caption=im["caption"], after=im["after"]))

    words = len(text.split())
    out = dict(slug=slug, date=r["date"], modified=r.get("modified", r["date"]), title=r["title"],
               description=r["description"], h1=r["h1"], excerpt=r["excerpt"], body_html=body,
               faq=r.get("faq", []), read=f"чтение ~{max(3, round(words / 180))} минут", crumb=r.get("crumb", r["h1"][:40]),
               cover=f"/assets/img/articles/{slug}-cover.jpg", cover_alt=r["cover_alt"], images=images,
               sources=[u.strip() for u in re.split(r"[\s,]+", r["source_urls"]) if u.strip()],
               main_query=r.get("main_query", ""), written_by="gemini", reviewed_by="claude", status="published")
    ART.mkdir(parents=True, exist_ok=True)
    (ART / f"{slug}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Записано: src/articles/{slug}.json, картинок: {len(images) + 1}")


if __name__ == "__main__":
    main()
