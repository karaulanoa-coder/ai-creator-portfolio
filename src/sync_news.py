"""Синхронизация новых строк из Google Таблицы (CSV) в src/news/*.json и assets/img/news/*.webp."""
import csv
import io
import json
import os
import re
import urllib.request
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
NEWS_DIR = REPO_ROOT / "src" / "news"
IMG_DIR = REPO_ROOT / "assets" / "img" / "news"


def to_direct_image_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    m = re.search(r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)", url)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    m2 = re.search(r"drive\.google\.com/open\?id=([a-zA-Z0-9_-]+)", url)
    if m2:
        return f"https://drive.google.com/uc?export=download&id={m2.group(1)}"
    return url


def download_and_optimize_cover(image_url: str, slug: str, name: str = "") -> str:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    target = IMG_DIR / f"{name or slug}.webp"
    if target.exists():
        return f"/assets/img/news/{name or slug}.webp"
    direct_url = to_direct_image_url(image_url)
    if not direct_url:
        return None
    try:
        req = urllib.request.Request(direct_url, headers={"User-Agent": "wald-ai-news-sync/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        with Image.open(io.BytesIO(raw)) as im:
            im = im.convert("RGB")
            # центр-кроп до 16:9 и ровно 1200×675 (требование Discover/Дзена к превью)
            w, h = im.size
            if w / h > 16 / 9:
                nw = round(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = round(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            im = im.resize((1200, 675), Image.Resampling.LANCZOS)
            im.save(target, "WEBP", quality=82, method=6)
        return f"/assets/img/news/{name or slug}.webp"
    except Exception as e:
        print(f"[sync_news] Не удалось скачать обложку для {slug}: {e}. "
              "Проверьте доступ «Все, у кого есть ссылка». Новость будет взята при следующем запуске.")
        return None


def main() -> None:
    csv_url = os.environ.get("NEWS_SHEET_CSV_URL", "").strip()
    if not csv_url:
        raise SystemExit("Не задана переменная окружения NEWS_SHEET_CSV_URL")

    NEWS_DIR.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(csv_url, headers={"User-Agent": "wald-ai-news-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8-sig")

    # slug снятых после проверки новостей: таблица не должна вернуть их на сайт
    skip_file = NEWS_DIR / "_removed.txt"
    skip = {l.strip() for l in skip_file.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")} if skip_file.exists() else set()

    reader = csv.DictReader(io.StringIO(text))
    added = 0
    for row in reader:
        slug = (row.get("slug") or "").strip().lower()
        status = (row.get("status") or "ready").strip().lower()
        if not slug or status not in {"ready", "published"}:
            continue
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            print(f"[sync_news] Пропуск: недопустимый slug {slug!r}")
            continue
        if not (row.get("h1") or "").strip() or len((row.get("body_html") or "").strip()) < 300:
            print(f"[sync_news] Пропуск {slug}: нет заголовка или текста")
            continue
        date_iso = (row.get("date") or "").strip()[:10] or __import__("datetime").date.today().isoformat()
        # Пропускаем, если файл с таким slug уже есть в репозитории
        if slug in skip:
            continue
        if any(NEWS_DIR.glob(f"*-{slug}.json")) or (NEWS_DIR / f"{slug}.json").exists():
            continue

        image_path = download_and_optimize_cover(row.get("image_url", ""), slug)
        if not image_path:
            continue

        # Второе фото внутри текста (необязательное): не скачалось — новость выходит без него
        body_image = {}
        if (row.get("body_image_url") or "").strip():
            body_path = download_and_optimize_cover(row["body_image_url"], slug, f"{slug}-2")
            if body_path:
                body_image = {
                    "body_image": body_path,
                    "body_image_alt": (row.get("body_image_alt") or "").strip(),
                    "body_image_title": (row.get("body_image_title") or "").strip(),
                    "body_image_caption": (row.get("body_image_caption") or "").strip(),
                }
        tags = [t.strip() for t in (row.get("tags") or "").split(",") if t.strip()]
        payload = {
            "date": date_iso,
            "slug": slug,
            "title": (row.get("title") or "").strip(),
            "description": (row.get("description") or "").strip(),
            "h1": (row.get("h1") or "").strip(),
            "excerpt": (row.get("excerpt") or "").strip(),
            "body_html": (row.get("body_html") or "").strip(),
            "tags": tags,
            "source_name": (row.get("source_link") or "Первоисточник").strip(),
            "source_url": (row.get("source_url") or "").strip(),
            "image": image_path,
            "image_alt": (row.get("image_alt") or row.get("h1") or "").strip(),
            "image_title": (row.get("image_title") or row.get("title") or "").strip(),
            "image_caption": (row.get("image_caption") or "").strip(),
            **body_image,
        }
        out_file = NEWS_DIR / f"{date_iso}-{slug}.json"
        out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[sync_news] Добавлена новость: {out_file.name}")
        added += 1

    print(f"[sync_news] Готово. Новых новостей: {added}")


if __name__ == "__main__":
    main()
