"""Иллюстрации для статей: схемы, сравнения, чек-листы и таблицы в стиле сайта.

Картинки рисуются из HTML через Playwright и кладутся в assets/img/ill/*.webp.
Тексты на картинках берутся только из самих статей — новых фактов здесь нет.

Запуск:  python3 illustrations.py /путь/к/репозиторию [slug ...]
Нужны Playwright, Pillow и /usr/bin/google-chrome.
"""
import html as H
import io
import sys
from pathlib import Path

W = 1200
FONTS = "../assets/fonts"  # относительно временного HTML в корне репозитория/src

CSS = """
@font-face{font-family:Onest;font-weight:100 1000;src:url(FONTS/commissioner-cyrillic-wght-normal.woff2);unicode-range:U+0400-04FF,U+2116}
@font-face{font-family:Onest;font-weight:100 1000;src:url(FONTS/commissioner-latin-wght-normal.woff2);unicode-range:U+0000-00FF,U+2000-20BC,U+20BE-22FF}
@font-face{font-family:Onest;font-weight:100 1000;src:url(FONTS/commissioner-latin-ext-wght-normal.woff2);unicode-range:U+20BD}
@font-face{font-family:Alum;font-weight:100 1000;src:url(FONTS/alumni-sans-cyrillic-wght-normal.woff2);unicode-range:U+0400-04FF,U+2116}
@font-face{font-family:Alum;font-weight:100 1000;src:url(FONTS/alumni-sans-latin-wght-normal.woff2);unicode-range:U+0000-00FF,U+2000-20BC,U+20BE-22FF}
@font-face{font-family:Alum;font-weight:100 1000;src:url(FONTS/alumni-sans-latin-ext-wght-normal.woff2);unicode-range:U+20BD}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1200px;background:#f3f1ef;font-family:Onest,sans-serif;color:#15151b}
.c{position:relative;padding:56px 64px 44px;background:#f3f1ef;overflow:hidden}
.eye{font:600 15px Onest;color:#4b4b56;margin-bottom:14px}
h1{font:800 66px/.9 Alum,sans-serif;text-transform:uppercase;letter-spacing:-.015em;margin-bottom:34px;max-width:980px}
.foot{display:flex;justify-content:space-between;margin-top:34px;font:500 15px Onest;color:#4b4b56;opacity:.8}
.card{background:#ffffff;border-radius:16px}
/* flow */
.flow{display:grid;gap:18px}
.step{padding:24px 24px 26px;position:relative}
.num{width:44px;height:44px;border-radius:50%;background:#15151b;color:#f4f0e8;display:grid;place-items:center;font:600 19px Onest;margin-bottom:16px}
.st{font:600 22px/1.25 Onest;margin-bottom:8px}
.sx{font:400 17px/1.45 Onest;color:#4b4b56}
.arrow{position:absolute;right:-17px;top:42px;width:16px;height:16px;border-top:3px solid #d92f14;border-right:3px solid #d92f14;transform:rotate(45deg);z-index:2}
/* compare */
.cmp{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.col{padding:28px 30px}
.ch{font:600 22px/1.2 Onest;margin-bottom:20px;display:flex;align-items:center;gap:12px}
.dot{width:14px;height:14px;border-radius:50%}
.it{display:flex;gap:14px;padding:13px 0;border-top:1px solid rgba(31,34,25,.16);font:400 19px/1.4 Onest}
.it:first-of-type{border-top:0}
.mk{flex:none;width:26px;height:26px;border-radius:8px;display:grid;place-items:center;font:600 15px Onest;margin-top:1px}
.ok .mk{background:#ffd9cc;color:#15151b}
.no .mk{background:#ecc9c0;color:#8f1a14}
.no .dot{background:#15151b}.ok .dot{background:#ff5b3e}
/* checklist */
.chk{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.chk.one{grid-template-columns:1fr}
.ci{display:flex;gap:16px;padding:20px 22px;align-items:flex-start}
.box{flex:none;width:30px;height:30px;border-radius:9px;background:#ffd9cc;display:grid;place-items:center;color:#15151b;font:600 17px Onest}
.cit{font:600 20px/1.3 Onest}.cix{font:400 17px/1.45 Onest;color:#4b4b56;margin-top:4px}
/* table */
table{width:100%;border-collapse:separate;border-spacing:0;overflow:hidden;border-radius:20px;border:0}
th{background:#15151b;color:#f4f0e8;text-align:left;font:600 18px/1.3 Onest;padding:16px 20px}
td{font:400 18px/1.4 Onest;padding:15px 20px;border-top:1px solid rgba(31,34,25,.16);background:#ffffff;vertical-align:top}
td:first-child{font-weight:600;color:#15151b}
tr:nth-child(even) td{background:#f8f5f2}
td.hl{color:#b3270f;font-weight:600}
/* timeline */
.tl{display:flex;gap:10px;margin-bottom:22px}
.seg{border-radius:16px;padding:20px 20px 22px;min-height:150px}
.sl{font:600 15px Onest;opacity:.9;margin-bottom:10px}
.stt{font:600 21px/1.3 Onest;margin-bottom:6px}.sxx{font:400 16px/1.4 Onest;opacity:.85}
.scale{display:flex;justify-content:space-between;font:500 15px Onest;color:#4b4b56}
/* cards */
.cards{display:grid;gap:18px}
.cd{padding:26px 26px 28px}
.tag{display:inline-block;font:600 14px Onest;color:#15151b;background:#ffd9cc;border-radius:999px;padding:6px 12px;margin-bottom:16px}
.cdt{font:600 23px/1.25 Onest;margin-bottom:10px}.cdx{font:400 18px/1.45 Onest;color:#4b4b56}
/* calendar */
.cal{display:grid;grid-template-columns:120px repeat(7,1fr);gap:8px}
.cal .hd{font:600 15px Onest;color:#4b4b56;text-align:center;padding:6px 0}
.cal .wk{font:600 16px Onest;color:#4b4b56;display:flex;align-items:center}
.cal .cell{min-height:74px;border-radius:12px;background:#ffffff;border:1px solid rgba(31,34,25,.1);padding:8px}
.chip{border-radius:9px;padding:7px 8px;font:600 13px/1.25 Onest;color:#15151b}
.legend{display:flex;flex-wrap:wrap;gap:14px 26px;margin-top:22px;font:500 16px Onest;color:#15151b}
.legend span{display:inline-flex;align-items:center;gap:9px}.legend i{width:16px;height:16px;border-radius:5px;display:inline-block}
"""

PAL = ["#ffc9b8", "#bcdcff", "#ffe0a8", "#ffc6d8", "#dcd8ff", "#e6e3dd"]
SEG = ["#ffc9b8", "#ffe0a8", "#bcdcff", "#ffc6d8", "#ffc9b8", "#ffe0a8"]


def e(s):
    return H.escape(s, quote=False)


def frame(eyebrow, title, inner):
    return (f'<div class="c"><div class="eye">{e(eyebrow)}</div><h1>{e(title)}</h1>{inner}'
            f'<div class="foot"><span>wald-ai.ru</span><span>Олег Вальд · AI-креатор</span></div></div>')


def r_flow(s):
    steps = s["steps"]
    cols = s.get("cols") or (len(steps) if len(steps) <= 4 else 3)
    out = []
    for i, (t, x) in enumerate(steps):
        last_in_row = (i % cols == cols - 1) or i == len(steps) - 1
        arrow = '' if last_in_row else '<i class="arrow"></i>'
        out.append(f'<div class="card step">{arrow}<div class="num">{i+1}</div><div class="st">{e(t)}</div><div class="sx">{e(x)}</div></div>')
    return f'<div class="flow" style="grid-template-columns:repeat({cols},1fr)">' + "".join(out) + '</div>'


def r_compare(s):
    def col(cls, title, items, mark):
        its = "".join(f'<div class="it"><span class="mk">{mark}</span><span>{e(t)}</span></div>' for t in items)
        return f'<div class="card col {cls}"><div class="ch"><i class="dot"></i>{e(title)}</div>{its}</div>'
    lm, rm = s.get("marks", ("✓", "✕"))
    rcls = s.get("right_cls", "no")
    return f'<div class="cmp">{col("ok", s["left"][0], s["left"][1], lm)}{col(rcls, s["right"][0], s["right"][1], rm)}</div>'


def r_check(s):
    one = " one" if s.get("one") else ""
    items = []
    for it in s["items"]:
        t, x = (it, "") if isinstance(it, str) else it
        items.append(f'<div class="card ci"><span class="box">✓</span><div><div class="cit">{e(t)}</div>{("<div class=cix>" + e(x) + "</div>") if x else ""}</div></div>')
    return f'<div class="chk{one}">' + "".join(items) + '</div>'


def r_table(s):
    hl = set(s.get("hl_cols", []))
    th = "".join(f"<th>{e(h)}</th>" for h in s["head"])
    rows = "".join("<tr>" + "".join(f'<td{" class=hl" if j in hl else ""}>{e(c)}</td>' for j, c in enumerate(r)) + "</tr>" for r in s["rows"])
    widths = s.get("widths")
    cg = ("<colgroup>" + "".join(f'<col style="width:{w}%">' for w in widths) + "</colgroup>") if widths else ""
    return f"<table>{cg}<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>"


def r_timeline(s):
    segs = "".join(
        f'<div class="seg" style="flex:{w};background:{SEG[i % len(SEG)]}"><div class="sl">{e(l)}</div><div class="stt">{e(t)}</div><div class="sxx">{e(x)}</div></div>'
        for i, (l, w, t, x) in enumerate(s["segments"]))
    scale = "".join(f"<span>{e(m)}</span>" for m in s.get("scale", []))
    return f'<div class="tl">{segs}</div><div class="scale">{scale}</div>'


def r_cards(s):
    cols = s.get("cols", len(s["cards"]))
    cs = "".join(f'<div class="card cd"><span class="tag">{e(tag)}</span><div class="cdt">{e(t)}</div><div class="cdx">{e(x)}</div></div>' for tag, t, x in s["cards"])
    return f'<div class="cards" style="grid-template-columns:repeat({cols},1fr)">{cs}</div>'


def r_calendar(s):
    days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    rub = s["rubrics"]
    out = ['<div class="cal"><div></div>'] + [f'<div class="hd">{d}</div>' for d in days]
    for wi, week in enumerate(s["weeks"]):
        out.append(f'<div class="wk">Неделя {wi+1}</div>')
        for d in range(7):
            v = week.get(d)
            if v is None:
                out.append('<div class="cell"></div>')
            else:
                ri, text = v
                out.append(f'<div class="cell"><div class="chip" style="background:{PAL[ri]}">{e(text)}</div></div>')
    out.append('</div><div class="legend">' + "".join(f'<span><i style="background:{PAL[i]}"></i>{e(r)}</span>' for i, r in enumerate(rub)) + '</div>')
    return "".join(out)


R = dict(flow=r_flow, compare=r_compare, check=r_check, table=r_table, timeline=r_timeline, cards=r_cards, calendar=r_calendar)


COVERS = {  # файл: (заголовок, ролик на мониторе, сдвиг цветного света, поворот)
    "cover-ii-agenty.jpg": ("ИИ-агенты для бизнеса", "jobs", 0.37, -.62),
    "cover-ii-perevod.jpg": ("ИИ-перевод видео с вашим голосом", "e3", 0.74, -.5),
    "cover-kak-sdelat-reklamnyj-rolik.jpg": ("Как сделать рекламный ролик на нейросети", "vit", 1.11, -.38),
    "cover-kak-sozdat-avatara.jpg": ("Как создать ИИ-аватара", "e1", 1.48, -.55),
    "cover-kontent-plan.jpg": ("Контент-план для соцсетей на ИИ-видео", "bmw", 1.85, -.42),
    "cover-luchshie-nejroseti.jpg": ("Лучшие нейросети для видео 2026", "s1", 0.02, -.6),
    "cover-markirovka-ii-kontenta.jpg": ("Маркировка ИИ-контента в России", "e2", 0.39, -.4),
    "cover-scenarij.jpg": ("Сценарий для видео нейросетью", "s2", 0.76, -.55),
    "cover-skolko-stoit-ii-avatar.jpg": ("Сколько стоит ИИ-аватар для бизнеса", "e4", 1.13, -.5),
    "cover-skolko-stoit-ii-rolik.jpg": ("Сколько стоит ИИ-ролик", "bot", 1.50, -.36),
    "cover-video-dlya-kartochki.jpg": ("Видео для карточки товара на Ozon и Wildberries", "vit", 1.87, -.6),
    "cover-video-iz-foto.jpg": ("Нейросеть: видео из фото", "bot", 0.04, -.5),
    "cover-videooblozhka.jpg": ("Видеообложка на Ozon и Wildberries", "vit", 0.41, -.36),
    "og-cover.jpg": ("ИИ-видео и реклама для бизнеса", "e1", 0.78, -.46),
}


def render_covers(repo, only=None):
    """Обложки 1200×670 с 3D-монитором. Нужен локальный сервер: сцена грузится как модуль."""
    import functools, http.server, threading
    from playwright.sync_api import sync_playwright
    from PIL import Image
    repo = Path(repo).resolve()
    H_ = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(repo))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H_)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp = repo / "src" / "_cover_tmp.html"
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"])
        for name, (title, clip, shift, ry) in COVERS.items():
            if only and name not in only:
                continue
            h = 630 if name.startswith("og-") else 670
            pg = b.new_page(viewport={"width": 1200, "height": h}, reduced_motion="reduce")
            tmp.write_text(f'''<!doctype html><html lang="ru"><meta charset="utf-8"><link rel="stylesheet" href="/assets/css/site.css">
<style>html,body{{height:100%;overflow:hidden}}h1{{position:absolute;left:72px;top:72px;width:620px;z-index:1;font-size:{104 if len(title) > 34 else 124}px;margin:0}}p{{z-index:1;position:absolute;left:72px;bottom:60px;margin:0;font-weight:500;font-size:26px}}.slot{{left:700px;top:26px;width:460px;height:610px}}</style>
<body><canvas id="stage"></canvas><div class="slot" data-slot="hero" data-clips="{clip}" data-ry="{ry}" data-s="{shift}"></div><h1>{e(title).replace("ИИ-", "ИИ&#8288;-&#8288;")}</h1><p>Олег Вальд, wald-ai.ru</p><script type="module" src="/assets/js/scene.js"></script></body></html>''', encoding="utf-8")
            pg.goto(f"http://127.0.0.1:{srv.server_port}/src/_cover_tmp.html")
            pg.wait_for_function("window.__ready", timeout=60000)
            pg.evaluate("()=>new Promise(r=>{let i=0;const f=()=>++i>14?r():requestAnimationFrame(f);f()})")
            png = pg.screenshot(timeout=60000)
            Image.open(io.BytesIO(png)).convert("RGB").save(repo / "assets/img" / name, "JPEG", quality=88, optimize=True, progressive=True)
            pg.close()
            print(name)
        b.close()
    srv.shutdown()
    tmp.unlink(missing_ok=True)


def render(repo, specs, only=None):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    repo = Path(repo).resolve()
    outdir = repo / "assets/img/ill"
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = repo / "src" / "_ill_tmp.html"
    done = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": 800}, device_scale_factor=1)
        for slug, s in specs.items():
            if only and slug not in only:
                continue
            inner = R[s["kind"]](s)
            doc = f'<!doctype html><meta charset="utf-8"><style>{CSS.replace("FONTS", FONTS)}</style><body>{frame(s["eyebrow"], s["title"], inner)}</body>'
            tmp.write_text(doc, encoding="utf-8")
            pg.goto(tmp.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(150)
            png = pg.locator(".c").screenshot()
            im = Image.open(io.BytesIO(png)).convert("RGB")
            im.save(outdir / f"{slug}.webp", "WEBP", quality=86, method=6)
            done.append((slug, im.size))
        b.close()
    tmp.unlink(missing_ok=True)
    return done


if __name__ == "__main__":
    from figures import SPECS
    if "covers" in sys.argv[2:]:
        render_covers(sys.argv[1], {x for x in sys.argv[2:] if x != "covers"} or None)
        sys.exit()
    res = render(sys.argv[1], SPECS, set(sys.argv[2:]) or None)
    for slug, size in res:
        print(slug, size)
