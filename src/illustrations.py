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
@font-face{font-family:Onest;font-weight:400;src:url(FONTS/onest-cyrillic-400-normal.woff2)}
@font-face{font-family:Onest;font-weight:500;src:url(FONTS/onest-cyrillic-500-normal.woff2)}
@font-face{font-family:Onest;font-weight:600;src:url(FONTS/onest-cyrillic-600-normal.woff2)}
@font-face{font-family:Onest;font-weight:700;src:url(FONTS/onest-cyrillic-700-normal.woff2)}
@font-face{font-family:OnestL;font-weight:400;src:url(FONTS/onest-latin-400-normal.woff2)}
@font-face{font-family:OnestL;font-weight:600;src:url(FONTS/onest-latin-600-normal.woff2)}
@font-face{font-family:Unb;font-weight:700;src:url(FONTS/unbounded-cyrillic-700-normal.woff2)}
@font-face{font-family:UnbL;font-weight:600;src:url(FONTS/unbounded-latin-600-normal.woff2)}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1200px;background:#021a30;font-family:OnestL,Onest,sans-serif;color:#f4f8fc}
.c{position:relative;padding:56px 64px 44px;background:
  radial-gradient(900px 420px at 92% -10%,rgba(63,146,210,.32),transparent 60%),
  radial-gradient(700px 380px at -5% 110%,rgba(11,97,164,.35),transparent 60%),#021a30;overflow:hidden}
.eye{font:600 15px OnestL,Onest;letter-spacing:.14em;text-transform:uppercase;color:#7fb4dd;margin-bottom:14px}
h1{font:700 38px/1.18 UnbL,Unb,sans-serif;letter-spacing:-.01em;margin-bottom:34px;max-width:980px}
.foot{display:flex;justify-content:space-between;margin-top:34px;font:500 15px OnestL,Onest;color:#a9c3da;opacity:.8}
.card{background:linear-gradient(180deg,rgba(6,43,76,.95),rgba(3,35,63,.95));border:1px solid rgba(102,163,210,.22);border-radius:22px}
/* flow */
.flow{display:grid;gap:18px}
.step{padding:24px 24px 26px;position:relative}
.num{width:44px;height:44px;border-radius:50%;background:#0b61a4;display:grid;place-items:center;font:700 19px UnbL,Unb;margin-bottom:16px;box-shadow:0 0 0 6px rgba(63,146,210,.15)}
.st{font:600 22px/1.25 OnestL,Onest;margin-bottom:8px}
.sx{font:400 17px/1.45 OnestL,Onest;color:#a9c3da}
.arrow{position:absolute;right:-17px;top:42px;width:16px;height:16px;border-top:3px solid #3f92d2;border-right:3px solid #3f92d2;transform:rotate(45deg);z-index:2}
/* compare */
.cmp{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.col{padding:28px 30px}
.ch{font:700 22px/1.2 UnbL,Unb;margin-bottom:20px;display:flex;align-items:center;gap:12px}
.dot{width:14px;height:14px;border-radius:50%}
.it{display:flex;gap:14px;padding:13px 0;border-top:1px solid rgba(102,163,210,.16);font:400 19px/1.4 OnestL,Onest}
.it:first-of-type{border-top:0}
.mk{flex:none;width:26px;height:26px;border-radius:8px;display:grid;place-items:center;font:700 15px OnestL,Onest;margin-top:1px}
.ok .mk{background:rgba(63,146,210,.25);color:#9fd0f5}
.no .mk{background:rgba(255,140,120,.16);color:#ffb3a5}
.no .dot{background:#ff9c8a}.ok .dot{background:#3f92d2}
/* checklist */
.chk{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.chk.one{grid-template-columns:1fr}
.ci{display:flex;gap:16px;padding:20px 22px;align-items:flex-start}
.box{flex:none;width:30px;height:30px;border-radius:9px;border:2px solid #3f92d2;display:grid;place-items:center;color:#9fd0f5;font:700 17px OnestL,Onest}
.cit{font:600 20px/1.3 OnestL,Onest}.cix{font:400 17px/1.45 OnestL,Onest;color:#a9c3da;margin-top:4px}
/* table */
table{width:100%;border-collapse:separate;border-spacing:0;overflow:hidden;border-radius:20px;border:1px solid rgba(102,163,210,.22)}
th{background:#0b61a4;text-align:left;font:600 18px/1.3 OnestL,Onest;padding:16px 20px}
td{font:400 18px/1.4 OnestL,Onest;padding:15px 20px;border-top:1px solid rgba(102,163,210,.16);background:rgba(6,43,76,.85);vertical-align:top}
td:first-child{font-weight:600;color:#f4f8fc}
tr:nth-child(even) td{background:rgba(3,35,63,.9)}
td.hl{color:#9fd0f5;font-weight:600}
/* timeline */
.tl{display:flex;gap:10px;margin-bottom:22px}
.seg{border-radius:16px;padding:20px 20px 22px;min-height:150px}
.sl{font:700 15px OnestL,Onest;letter-spacing:.08em;text-transform:uppercase;opacity:.9;margin-bottom:10px}
.stt{font:600 21px/1.3 OnestL,Onest;margin-bottom:6px}.sxx{font:400 16px/1.4 OnestL,Onest;opacity:.85}
.scale{display:flex;justify-content:space-between;font:500 15px OnestL,Onest;color:#a9c3da}
/* cards */
.cards{display:grid;gap:18px}
.cd{padding:26px 26px 28px}
.tag{display:inline-block;font:600 14px OnestL,Onest;letter-spacing:.08em;text-transform:uppercase;color:#9fd0f5;background:rgba(63,146,210,.18);border-radius:999px;padding:6px 12px;margin-bottom:16px}
.cdt{font:700 23px/1.25 UnbL,Unb;margin-bottom:10px}.cdx{font:400 18px/1.45 OnestL,Onest;color:#a9c3da}
/* calendar */
.cal{display:grid;grid-template-columns:120px repeat(7,1fr);gap:8px}
.cal .hd{font:600 15px OnestL,Onest;color:#a9c3da;text-align:center;padding:6px 0}
.cal .wk{font:600 16px OnestL,Onest;color:#a9c3da;display:flex;align-items:center}
.cal .cell{min-height:74px;border-radius:12px;background:rgba(6,43,76,.6);border:1px solid rgba(102,163,210,.12);padding:8px}
.chip{border-radius:9px;padding:7px 8px;font:600 13px/1.25 OnestL,Onest;color:#021a30}
.legend{display:flex;flex-wrap:wrap;gap:14px 26px;margin-top:22px;font:500 16px OnestL,Onest;color:#d7e6f3}
.legend span{display:inline-flex;align-items:center;gap:9px}.legend i{width:16px;height:16px;border-radius:5px;display:inline-block}
"""

PAL = ["#7fb4dd", "#4fd1c5", "#f6c177", "#b4a7ff", "#9fe3a6", "#66a3d2"]
SEG = ["#0b61a4", "#25567b", "#3f92d2", "#033e6b", "#1d6fae", "#2a5d86"]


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


COVER_CSS = """
.cv{width:1200px;height:670px;position:relative;padding:92px 80px;background:
 radial-gradient(520px 420px at 78% 16%,rgba(63,146,210,.55),transparent 70%),
 radial-gradient(700px 500px at 0% 100%,rgba(11,97,164,.6),transparent 65%),linear-gradient(120deg,#062a5a,#0a2a48 55%,#06263f)}
.cv .lb{font:700 28px OnestL,Onest;letter-spacing:.06em;color:#9cc4e4}
.cv .tt{font:700 64px/1.22 OnestL,Onest;margin-top:90px;max-width:900px}
.cv .ft{position:absolute;left:80px;bottom:56px;font:700 30px OnestL,Onest;color:#9cc4e4}
.cv img{position:absolute;right:70px;top:70px;width:120px;height:120px}
"""


def cover_html(label, title, logo):
    return (f'<div class="cv"><div class="lb">{e(label)}</div><div class="tt">{e(title)}</div>'
            f'<img src="{logo}"><div class="ft">wald-ai.ru · Олег Вальд</div></div>')


def render_cover(repo, name, label, title):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    repo = Path(repo)
    tmp = repo / "src" / "_cover_tmp.html"
    tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS.replace("FONTS", FONTS)}{COVER_CSS}</style>'
                   f'<body style="width:1200px">{cover_html(label, title, "../assets/img/logo-640.webp")}</body>', encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": 670})
        pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        png = pg.locator(".cv").screenshot()
        b.close()
    tmp.unlink(missing_ok=True)
    Image.open(io.BytesIO(png)).convert("RGB").save(repo / "assets/img" / name, "JPEG", quality=86, optimize=True, progressive=True)


def render(repo, specs, only=None):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    repo = Path(repo)
    outdir = repo / "assets/img/ill"
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = repo / "src" / "_ill_tmp.html"
    done = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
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
    res = render(sys.argv[1], SPECS, set(sys.argv[2:]) or None)
    for slug, size in res:
        print(slug, size)
