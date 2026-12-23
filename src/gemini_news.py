"""Ежедневная новость от Gemini через API: поиск, текст и две картинки.

Запускается в GitHub Actions перед сборкой. Задание для Gemini лежит в src/gemini/news_prompt.md.
Если ключа GEMINI_API_KEY нет или новость за сегодня уже есть, ничего не делает.
Пишет src/news/<дата>-<slug>.json и assets/img/news/<slug>.webp, <slug>-2.webp.
Последняя строка вывода: «[gemini_news] Готово. Новых новостей: N».
"""
import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
NEWS_DIR = ROOT / "src" / "news"
IMG_DIR = ROOT / "assets" / "img" / "news"
PROMPT_FILE = ROOT / "src" / "gemini" / "news_prompt.md"
API = "https://generativelanguage.googleapis.com/v1beta"
MSK = timezone(timedelta(hours=3))

# Модели выбираются из списка доступных ключу: Google часто переименовывает и снимает модели.
# Порядок: новее версия выше, при равной версии pro выше flash. Если модель упирается в лимиты,
# берём следующую. Явно можно задать переменными GEMINI_TEXT_MODEL и GEMINI_IMAGE_MODEL.
TEXT_RE = re.compile(r"^gemini-(\d+(?:\.\d+)?)-(pro|flash)(-preview)?(-[\d-]+)?$")
LITE_RE = re.compile(r"^gemini-(\d+(?:\.\d+)?)-(flash)-lite(-preview)?(-[\d-]+)?$")  # на бесплатном уровне часто доступны только они
IMAGE_RE = re.compile(r"^gemini-(\d+(?:\.\d+)?)-(pro|flash)-image(-preview)?(-[\d-]+)?$")


ALLOWED_TAGS = {"p", "h2", "a", "strong", "ul", "li"}
STAMPS = ["в эпоху", "революционн", "давайте разберёмся", "уникальн", "погрузимся",
          "играет ключевую роль", "открывает новые горизонты"]


def log(msg: str) -> None:
    print(f"[gemini_news] {msg}", flush=True)


def http_json(url: str, payload=None, key: str = "", timeout: int = 240) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:1500]
            last = RuntimeError(f"HTTP {e.code}: {body}")
            if e.code == 429 and "limit: 0" in body:
                raise last  # квоты нет совсем — повторять бессмысленно
            if e.code not in (429, 500, 502, 503, 504):
                raise last
        except (urllib.error.URLError, TimeoutError) as e:
            last = RuntimeError(str(e))
        time.sleep(15 * (attempt + 1))
    raise last


def _rank(names, rx):
    found = []
    for n in names:
        m = rx.match(n)
        if m:
            found.append((float(m.group(1)), m.group(2) == "pro", not m.group(3), n))
    return [f[-1] for f in sorted(found, reverse=True)]


def pick_models(key: str) -> tuple:
    models, url = [], f"{API}/models?pageSize=1000"
    while url:
        res = http_json(url, key=key)
        models += res.get("models", [])
        tok = res.get("nextPageToken")
        url = f"{API}/models?pageSize=1000&pageToken={tok}" if tok else ""
    gen = [m["name"].split("/", 1)[1] for m in models if "generateContent" in m.get("supportedGenerationMethods", [])]
    text = _rank(gen, TEXT_RE)[:8] + _rank(gen, LITE_RE)[:3]
    image = _rank(gen, IMAGE_RE) or [n for n in gen if "image" in n]
    if os.environ.get("GEMINI_TEXT_MODEL"):
        text = [os.environ["GEMINI_TEXT_MODEL"]] + text
    if os.environ.get("GEMINI_IMAGE_MODEL"):
        image = [os.environ["GEMINI_IMAGE_MODEL"]] + image
    return text, image[:6]


def is_access_error(e: Exception) -> bool:
    return bool(re.match(r"HTTP (403|404|429)", str(e))) or "quota" in str(e).lower()


def recent_news(days: int = 14) -> tuple:
    files = sorted(NEWS_DIR.glob("*.json"), reverse=True)
    titles, images = [], []
    for f in files[:20]:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        titles.append(f"{d.get('date', '')}: {d.get('h1') or d.get('title', '')}")
        for k in ("image_alt", "body_image_alt"):
            if d.get(k) and len(images) < 10:
                images.append(d[k])
    return titles[:days], images


def extract_json(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def plain_len(html: str) -> int:
    return len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip())


def clean_body(html: str) -> str:
    # внешние ссылки превращаем в текст, лишние теги убираем
    def a_repl(m):
        href = m.group(1)
        if href.startswith("/") and not href.startswith("//"):
            return m.group(0)
        mm = re.match(r"https?://(www\.)?wald-ai\.ru(/.*)", href)
        if mm:
            return m.group(0).replace(href, mm.group(2))
        return m.group(2)
    html = re.sub(r'<a\s+[^>]*href="([^"]*)"[^>]*>(.*?)</a>', a_repl, html, flags=re.S)
    html = re.sub(r"</?([a-zA-Z0-9]+)(\s[^>]*)?>",
                  lambda m: m.group(0) if m.group(1).lower() in ALLOWED_TAGS else "", html)
    html = re.sub(r"(?<![\w&/])#[A-Za-zА-Яа-яЁё0-9_]+", "", html)  # хэштеги
    return html.strip()


def validate(d: dict, today: str) -> list:
    errs = []
    need = ["slug", "title", "description", "h1", "excerpt", "body_html", "source_url",
            "image_prompt", "image_alt", "image_caption", "body_image_prompt", "body_image_alt", "body_image_caption"]
    for k in need:
        if not str(d.get(k, "")).strip():
            errs.append(f"пустое поле {k}")
    if errs:
        return errs
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+){1,7}", d["slug"]):
        errs.append("slug: только a-z, 0-9 и дефисы, 2–8 слов")
    if len(d["title"]) > 60:
        errs.append(f"title длиннее 60 знаков ({len(d['title'])})")
    if not 120 <= len(d["description"]) <= 170:
        errs.append(f"description должен быть 140–160 знаков, сейчас {len(d['description'])}")
    n = plain_len(d["body_html"])
    if not 1100 <= n <= 2300:
        errs.append(f"текст должен быть 1 200–2 000 знаков, сейчас {n}")
    if d["body_html"].count("<h2") < 2:
        errs.append("в тексте нужно 2–3 подзаголовка h2")
    if not re.match(r"https?://", d["source_url"]) or re.search(r"google\.com/search|vertexaisearch", d["source_url"]):
        errs.append("source_url должен быть прямой ссылкой на страницу первоисточника")
    if d["image_caption"].strip() == d["body_image_caption"].strip():
        errs.append("подписи к картинкам совпадают")
    ev = str(d.get("event_date", ""))[:10]
    try:
        if (datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(ev, "%Y-%m-%d")).days > 3:
            errs.append(f"событие от {ev} старше 3 суток — нужна более свежая новость")
    except ValueError:
        errs.append("event_date в формате ГГГГ-ММ-ДД")
    if (NEWS_DIR / "_removed.txt").exists() and d["slug"] in (NEWS_DIR / "_removed.txt").read_text(encoding="utf-8").split():
        errs.append("такой slug уже снят с сайта, возьми другую новость")
    if list(NEWS_DIR.glob(f"*-{d['slug']}.json")):
        errs.append("новость с таким slug уже есть, возьми другую тему")
    return errs


def resolve_url(url: str) -> str:
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.geturl()
    except Exception:
        return url


def write_news(key: str, model: str, today: str) -> dict:
    recent, recent_imgs = recent_news()
    prompt = (PROMPT_FILE.read_text(encoding="utf-8")
              .replace("{TODAY}", today)
              .replace("{RECENT}", "\n" + "\n".join(f"- {t}" for t in recent) if recent else "пока нет")
              .replace("{RECENT_IMAGES}", "; ".join(recent_imgs) or "пока нет"))
    contents = [{"role": "user", "parts": [{"text": prompt}]}]
    for attempt in range(3):
        res = http_json(f"{API}/models/{model}:generateContent",
                        {"contents": contents, "tools": [{"google_search": {}}],
                         "generationConfig": {"temperature": 0.7}}, key=key, timeout=300)
        cand = (res.get("candidates") or [{}])[0]
        parts = cand.get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        try:
            d = extract_json(text)
        except Exception as e:
            errs = [f"ответ не разобран как JSON: {e}"]
            d = None
        if d is not None:
            d["body_html"] = clean_body(str(d.get("body_html", "")))
            if re.search(r"vertexaisearch|grounding-api-redirect", str(d.get("source_url", ""))):
                d["source_url"] = resolve_url(d["source_url"])
            errs = validate(d, today)
            low = (d.get("body_html", "") + d.get("h1", "")).lower()
            stamps = [s for s in STAMPS if s in low]
            if stamps and attempt < 2:
                errs.append("убери штампы: " + ", ".join(stamps))
        if not errs:
            return d
        log(f"попытка {attempt + 1}: " + "; ".join(errs))
        contents += [{"role": "model", "parts": [{"text": text or "(пусто)"}]},
                     {"role": "user", "parts": [{"text": "Исправь и пришли JSON целиком заново: " + "; ".join(errs)}]}]
    raise RuntimeError("Gemini не прислал новость, которая проходит проверку: " + "; ".join(errs))


def gen_image(key: str, model: str, prompt: str) -> bytes:
    if not model:
        raise RuntimeError("нет модели для картинок")
    full = (prompt.strip() + ". Wide 16:9 editorial image, main subject centered, bright porcelain-white studio (#f3f1ef) with soft amber, coral (#ff5b3e), pink "
            "and sky-blue coloured light, graphite details. No text, no letters, no logos, no watermark, no person at a desk.")
    payload = {"contents": [{"parts": [{"text": full}]}],
               "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}
    try:
        res = http_json(f"{API}/models/{model}:generateContent", payload, key=key, timeout=300)
    except RuntimeError as e:
        if "imageConfig" not in str(e) and "aspect" not in str(e).lower():
            raise
        payload["generationConfig"].pop("imageConfig")
        res = http_json(f"{API}/models/{model}:generateContent", payload, key=key, timeout=300)
    for p in (res.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
        data = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
        if data:
            return base64.b64decode(data)
    raise RuntimeError("модель не вернула картинку: " + json.dumps(res)[:300])


def save_webp(raw: bytes, name: str) -> None:
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert("RGB")
        w, h = im.size
        if w / h > 16 / 9:
            nw = round(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = round(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im.resize((1200, 675), Image.Resampling.LANCZOS).save(IMG_DIR / f"{name}.webp", "WEBP", quality=82, method=6)


NEWS_PER_DAY = int(os.environ.get("NEWS_PER_DAY", "2"))  # сколько новостей в день пишет Gemini через API


def fallback_cover(seed: str) -> bytes:
    """Запасная обложка в цветах сайта, если картинка не сгенерировалась."""
    import random
    rnd = random.Random(seed)
    im = Image.new("RGB", (1200, 675), "#f3f1ef")
    glow = Image.new("RGB", (1200, 675), "#f3f1ef")
    d = ImageDraw.Draw(glow)
    for _ in range(5):
        x, y, r = rnd.randint(100, 1100), rnd.randint(80, 600), rnd.randint(120, 320)
        c = rnd.choice(["#ffcf80", "#ff7a5e", "#ff9ebd", "#8fc4ff"])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120)), 0.85)
    d = ImageDraw.Draw(im)
    for x in range(0, 1200, 60):
        d.line((x, 0, x, 675), fill="#ffffff", width=1)
    for y in range(0, 675, 60):
        d.line((0, y, 1200, y), fill="#ffffff", width=1)
    buf = io.BytesIO(); im.save(buf, "PNG")
    return buf.getvalue()


def main() -> None:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    today = os.environ.get("NEWS_DATE") or datetime.now(MSK).date().isoformat()
    if not key:
        log("ключ GEMINI_API_KEY не задан — пропуск. Готово. Новых новостей: 0")
        return
    have = len(list(NEWS_DIR.glob(f"{today}-*.json")))
    if have >= NEWS_PER_DAY:
        log(f"новостей за {today} уже {have} из {NEWS_PER_DAY} — пропуск. Готово. Новых новостей: 0")
        return
    NEWS_DIR.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    text_models, image_models = pick_models(key)
    log(f"модели: текст {text_models or '—'}, картинки {image_models or '—'}")
    if not text_models:
        raise RuntimeError("ключу недоступна ни одна текстовая модель Gemini")

    d, text_model = None, ""
    for text_model in text_models:
        try:
            d = write_news(key, text_model, today)
            break
        except RuntimeError as e:
            if not is_access_error(e):
                raise
            log(f"{text_model} недоступна: " + re.sub(r"\s+", " ", str(e))[:400])
    if d is None:
        raise RuntimeError("ни одна текстовая модель не ответила")
    slug = d["slug"]

    for field, name in (("image_prompt", slug), ("body_image_prompt", f"{slug}-2")):
        ok = False
        for image_model in image_models:
            try:
                save_webp(gen_image(key, image_model, d[field]), name)
                log(f"картинка {name}.webp готова ({image_model})")
                ok = True
                break
            except Exception as e:
                log(f"картинка {name} через {image_model} не получилась: " + re.sub(r"\s+", " ", str(e))[:400])
                if not is_access_error(e):
                    break
        if not ok and name == slug:
            save_webp(fallback_cover(slug), name)
            log("поставлена запасная обложка в цветах сайта")

    payload = {
        "date": today, "slug": slug,
        "title": d["title"].strip(), "description": d["description"].strip(),
        "h1": d["h1"].strip(), "excerpt": d["excerpt"].strip(), "body_html": d["body_html"],
        "tags": [],
        "source_name": str(d.get("source_name", "")).strip(), "source_url": d["source_url"].strip(),
        "image": f"/assets/img/news/{slug}.webp",
        "image_alt": d["image_alt"].strip(), "image_title": str(d.get("image_title", "")).strip() or d["image_alt"].strip(),
        "image_caption": d["image_caption"].strip(),
        "generated_by": f"gemini-api:{text_model}",
    }
    if (IMG_DIR / f"{slug}-2.webp").exists():
        payload.update({
            "body_image": f"/assets/img/news/{slug}-2.webp",
            "body_image_alt": d["body_image_alt"].strip(),
            "body_image_title": str(d.get("body_image_title", "")).strip() or d["body_image_alt"].strip(),
            "body_image_caption": d["body_image_caption"].strip(),
        })
    out = NEWS_DIR / f"{today}-{slug}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"Добавлена новость: {out.name}")
    log("Готово. Новых новостей: 1")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        log(f"ОШИБКА: {e}")
        log("Готово. Новых новостей: 0")
        sys.exit(1)
