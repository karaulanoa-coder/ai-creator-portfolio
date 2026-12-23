#!/usr/bin/env python3
"""Сборка статических страниц wald-ai.ru (общая шапка, подвал, мета-теги)."""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import works

OUT = pathlib.Path(sys.argv[1])
SITE = "https://wald-ai.ru"
TG = "https://t.me/olegwald"
TG_CH = "https://t.me/wald_video"
TT = "https://www.tiktok.com/@olegwald"
IG = "https://www.instagram.com/oleg.wald/"
YT = "https://www.youtube.com/@%D0%92%D0%9A%D0%A0%D0%90%D0%A2%D0%A6%D0%95-%D1%875%D1%8A/shorts"
TODAY = "2026-11-21"

ICON = {
 "tg": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.9 4.3 18.6 19.8c-.2 1.1-.9 1.4-1.8.9l-5-3.7-2.4 2.3c-.3.3-.5.5-1 .5l.4-5.1 9.2-8.3c.4-.4-.1-.6-.6-.2L6 13.4l-4.9-1.5c-1.1-.3-1.1-1.1.2-1.6L20.5 3c.9-.3 1.7.2 1.4 1.3Z"/></svg>',
 "play": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.9l10-6.5a1 1 0 0 0 0-1.7l-10-6.5A1 1 0 0 0 8 5.5Z"/></svg>',
 "film": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/></svg>',
 "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>',
 "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 3 2.5 15 0 18M12 3c-2.5 3-2.5 15 0 18"/></svg>',
 "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/></svg>',
 "mask": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 5c5 2 11 2 16 0v6c0 5-4 9-8 9s-8-4-8-9V5Z"/><path d="M8.5 10.5h2M13.5 10.5h2M9.5 15c1.5 1 3.5 1 5 0"/></svg>',
 "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/></svg>',
}

NAV = [("Работы", "/portfolio.html", "portfolio"), ("Услуги и цены", "/#uslugi", "uslugi"),
       ("Контент-завод", "/kontent-zavod.html", "zavod"),
       ("Внедрение ИИ", "/vnedrenie-ii-v-biznes.html", "vnedrenie"), ("Блог", "/blog.html", "blog"),
       ("Новости", "/news.html", "news")]
CTA = "Обсудить ролик"

PERSON = {"@type": "Person", "@id": SITE + "/#person", "name": "Олег Вальд", "jobTitle": "AI-креатор",
          "url": SITE + "/", "image": SITE + "/assets/img/oleg-wald.jpg",
          "sameAs": [TG_CH, TG, TT, IG, YT]}


def head(title, desc, path, og_type="website", image="/assets/img/og-cover.jpg", schema=None,
         robots="index, follow, max-image-preview:large, max-snippet:-1", extra="", body=""):
    url = SITE + path
    img = SITE + image
    ld = ""
    if schema:
        ld = '\n<script type="application/ld+json">\n' + json.dumps(
            {"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False, indent=1) + "\n</script>"
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="ru_RU">
<meta property="og:site_name" content="Олег Вальд — AI-креатор">
<meta property="og:title" content="{title.split(' | ')[0]}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">{extra}
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#f3f1ef">
<link rel="preload" href="/assets/fonts/alumni-sans-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v=6">{ld}
<!-- Yandex.Metrika counter -->
<script type="text/javascript">
    (function(m,e,t,r,i,k,a){{
        m[i]=m[i]||function(){{(m[i].a=m[i].a||[]).push(arguments)}};
        m[i].l=1*new Date();
        for (var j = 0; j < document.scripts.length; j++) {{if (document.scripts[j].src === r) {{ return; }}}}
        k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
    }})(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=114471578', 'ym');

    ym(114471578, 'init', {{ssr:true, webvisor:true, clickmap:true, ecommerce:"dataLayer", referrer: document.referrer, url: location.href, accurateTrackBounce:true, trackLinks:true}});
</script>
<!-- /Yandex.Metrika counter -->
</head>
<body{f' class="{body}"' if body else ''}>
<noscript><div><img src="https://mc.yandex.ru/watch/114471578" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<a class="skip" href="#main">Перейти к содержанию</a>
'''


PAUSE = '<button class="pause" id="pause" type="button" aria-label="Остановить анимацию" title="Остановить анимацию"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path class="i1" d="M6 4v12M14 4v12"/><path class="i2" d="M6 4l10 6-10 6z"/></svg></button>'
STAGE = '<canvas id="stage" aria-hidden="true"></canvas>\n'
SCENE = '<script type="module" src="/assets/js/scene.js?v=2"></script>\n'


def header(active="", scene=False):
    links = "\n".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{n}</a>' for n, h, k in NAV)
    return (STAGE if scene else '') + f'''<header class="site-header">
 <div class="wrap site-header__in">
  <a class="brand" href="/" aria-label="Олег Вальд — на главную">
   <img src="/assets/img/logo-256.webp" width="34" height="34" alt="">Олег Вальд
  </a>
  <input type="checkbox" id="nav-toggle" class="nav-toggle">
  {PAUSE if scene else ''}<label for="nav-toggle" class="burger" aria-label="Открыть меню"><span></span></label>
  <nav class="nav" aria-label="Главное меню">
{links}
<a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
  </nav>
  <a class="btn btn--s head-cta" href="{TG}" target="_blank" rel="noopener">{CTA}</a>
 </div>
</header>
<main id="main">
'''


def footer_inner():
    return f'''<footer class="site-footer" id="kontakty">
  <div class="footer-grid">
   <div>
    <p><b>Олег Вальд</b>, AI-креатор. Москва, работаю онлайн с клиентами из России и других стран.</p>
   </div>
   <div>
    <h3>Связаться</h3>
    <ul>
     <li><a href="{TG}" target="_blank" rel="noopener">Telegram @olegwald</a></li>
     <li><a href="{TG_CH}" target="_blank" rel="noopener">Канал с кейсами</a></li>
     <li><a href="{TT}" target="_blank" rel="noopener">TikTok</a></li>
     <li><a href="{IG}" target="_blank" rel="noopener">Instagram*</a></li>
     <li><a href="{YT}" target="_blank" rel="noopener">YouTube Shorts</a></li>
    </ul>
   </div>
   <div>
    <h3>Услуги</h3>
    <ul>
     <li><a href="/ii-reklama.html">ИИ-реклама</a></li>
     <li><a href="/ii-avatar.html">ИИ-аватар</a></li>
     <li><a href="/kontent-zavod.html">Контент-завод</a></li>
     <li><a href="/video-dlya-marketplejsov.html">Для маркетплейсов</a></li>
     <li><a href="/ugc-video.html">ИИ UGC-видео</a></li>
     <li><a href="/vnedrenie-ii-v-biznes.html">Внедрение ИИ и боты</a></li>
     <li><a href="/lokalizaciya-video.html">Локализация</a></li>
     <li><a href="/dipfejk.html">Дипфейк</a></li>
    </ul>
   </div>
   <div>
    <h3>Сайт</h3>
    <ul>
     <li><a href="/portfolio.html">Портфолио</a></li>
     <li><a href="/#uslugi">Цены</a></li>
     <li><a href="/blog.html">Блог</a></li>
     <li><a href="/news.html">Новости ИИ</a></li>
    </ul>
   </div>
  </div>
  <div class="footer-bottom">© 2023–2026 Олег Вальд. * Instagram принадлежит компании Meta, признанной экстремистской организацией и запрещённой в России.</div>
</footer>'''


PAGE_END = '''<script src="/assets/js/site.js?v=7" defer></script>
</body>
</html>
'''
FOOTER = '</main>\n<div class="site-footer--page"><div class="wrap">' + footer_inner() + '</div></div>\n' + PAGE_END


CASES = [
 dict(id="frendi", post=71, tag="Монтаж и персонажи", title="EDIT-ы для соцсетей сервиса Frendi.AI",
      text="Динамичный монтаж, переходы и саунд-дизайн, ИИ-генерация персонажей, повышение качества пиксельных кадров.",
      result="Ролики хорошо разошлись в Instagram* и ВКонтакте."),
 dict(id="deepfake", post=66, tag="Дипфейк", title="Дипфейк и работа с персонажами",
      text="Реалистичная замена лица и интеграция персонажа в заданный сюжет — с согласия человека в кадре.", result=""),
]

PRICES = [
 ("Генерация одной сцены", "До 10 секунд. Промпт-инжиниринг, генерация, чистка артефактов, цветокоррекция.", "от 500 ₽"),
 ("Пакет 5 сцен", "До 50 секунд видео. Единый стиль и один персонаж во всех сценах.", "от 2 200 ₽"),
 ("Пакет 10 сцен", "Около 1,5 минуты видео. Консистентность героя, одежды и локаций от кадра к кадру.", "от 4 000 ₽"),
 ("Ролик под ключ, до 30 секунд", "Сценарий, 10–12 сцен, монтаж, динамичные субтитры, музыка и саунд-дизайн.", "от 3 000 ₽"),
 ("ИИ-аватар / цифровой двойник", "Обучение модели на вашем исходнике + 5 готовых роликов до 60 секунд.", "от 15 000 ₽"),
 ("Локализация ролика на другой язык", "Перевод, клонирование вашего голоса, точный липсинк под новую озвучку.", "от 2 000 ₽"),
]

SERVICES = [
 ("film", "Рекламный ролик под ключ", "Сценарий с хуком в первые секунды, 10–12 сгенерированных сцен, монтаж, субтитры, музыка. Для таргета, Instagram* Reels, Shorts и VK Клипов.", "от 3 000 ₽"),
 ("layers", "Контент-завод", "Свой конвейер массовой генерации: регулярно выпускаю и публикую видео для ваших соцсетей по контент-плану.", "по брифу"),
 ("user", "ИИ-аватар и цифровой двойник", "Обучаю модель на вашем коротком исходнике — дальше вы выпускаете экспертные видео без камеры и студии.", "от 15 000 ₽"),
 ("spark", "Видео для маркетплейсов", "Видеообложки и ролики для карточек Wildberries, Ozon и Яндекс Маркета по требованиям площадок.", "от 500 ₽ за сцену"),
 ("globe", "Локализация видео", "Перевод ролика на другой язык с клонированием вашего голоса и точным липсинком.", "от 2 000 ₽"),
 ("mask", "Дипфейк и персонажи", "Замена лица и перенос мимики на нужный видеоряд. Только с письменного согласия человека в кадре.", "по брифу"),
]

SERVICE_LINKS = {"Контент-завод": "/kontent-zavod.html", "Видео для маркетплейсов": "/video-dlya-marketplejsov.html", "Рекламный ролик под ключ": "/ii-reklama.html", "ИИ-аватар и цифровой двойник": "/ii-avatar.html",
                 "Локализация видео": "/lokalizaciya-video.html", "Дипфейк и персонажи": "/dipfejk.html"}

FAQ = [
 ("Как считается стоимость ИИ-видео?",
  "Базовая единица — сцена: одна генерация до 10 секунд готового видео. Чем больше сцен в проекте, тем ниже цена за штуку. Итог зависит от сложности сцен, количества правок и сроков, поэтому точную сумму называю после короткого брифа — обычно в течение дня."),
 ("Что нужно от меня, чтобы начать?",
  "Короткий бриф в Telegram: что за продукт, для какой площадки нужен ролик, какой формат и хронометраж, есть ли примеры, которые нравятся. Для ИИ-аватара дополнительно нужна короткая запись-исходник с хорошим светом и звуком."),
 ("Можно ли сделать ролик на другом языке моим голосом?",
  "Да. При локализации я перевожу текст, клонирую ваш голос и подгоняю движение губ под новую озвучку, поэтому ролик звучит вашим голосом на другом языке."),
 ("Это законно — дипфейк и цифровой двойник в рекламе?",
  "Я работаю только с лицами и голосами людей, которые дали на это письменное согласие. Помечать ролик как созданный с помощью ИИ — хорошая практика: так делают многие площадки, а в России нормы о маркировке ИИ-контента появятся с 1 марта 2027 года."),
 ("Чем ИИ-ролик лучше обычной съёмки?",
  "Не нужны студия, свет, актёры и съёмочные дни, а правки делаются точечной перегенерацией, а не пересъёмкой. Это удобно, когда роликов нужно много и быстро — например, для теста рекламных гипотез."),
]

SCRIPT_JS = '''// Окно с полной версией ролика: openVideo(id, название)
(function(){
  var A=document.currentScript.src.replace(/js\\/site\\.js.*$/,''),d,v;
  window.openVideo=function(id,title){
    if(!d){
      d=document.createElement('dialog'); d.className='vd'; d.setAttribute('aria-labelledby','vd-t');
      d.innerHTML='<div class="vd__h"><h3 id="vd-t"></h3><button type="button" aria-label="Закрыть"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div><video controls playsinline preload="none"></video>';
      document.body.appendChild(d); v=d.querySelector('video');
      d.querySelector('button').addEventListener('click',function(){d.close();});
      d.addEventListener('click',function(e){if(e.target===d)d.close();});
      d.addEventListener('close',function(){v.pause();v.removeAttribute('src');v.load();});
    }
    d.querySelector('h3').textContent=title; v.poster=A+'video/'+id+'.webp'; v.src=A+'video/'+id+'-full.mp4'; d.showModal();
    var p=v.play(); if(p) p.catch(function(){});
    if(typeof ym==='function') ym(114471578,'reachGoal','video_open');
  };
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-video]'); if(b) window.openVideo(b.dataset.video,b.dataset.title);});
})();
// Клавиши шапки и кнопки наклоняются к курсору
(function(){
  if(!window.matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference)').matches) return;
  document.querySelectorAll('.nav a,.btn').forEach(function(k){
    k.addEventListener('pointermove',function(e){var r=k.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height,s=k.style;
      s.setProperty('--ry',((x-.5)*16).toFixed(1)+'deg');s.setProperty('--rx',((.5-y)*22).toFixed(1)+'deg');s.setProperty('--gx',(x*100).toFixed(0)+'%');s.setProperty('--gy',(y*100).toFixed(0)+'%');});
    k.addEventListener('pointerleave',function(){k.style.setProperty('--rx','0deg');k.style.setProperty('--ry','0deg');});
  });
})();
// Цели Яндекс Метрики: клики по контактам и соцсетям
(function(){
  var goals = [['t.me/olegwald','tg_order'],['t.me/wald_video','tg_channel'],['instagram.com','instagram'],['tiktok.com','tiktok']];
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]'); if(!a || typeof ym !== 'function') return;
    for(var i=0;i<goals.length;i++){ if(a.href.indexOf(goals[i][0]) !== -1){ ym(114471578,'reachGoal',goals[i][1]); break; } }
  });
})();
// Закрывает мобильное меню после перехода по якорю
(function(){
  var t = document.getElementById('nav-toggle');
  if(!t) return;
  document.querySelectorAll('.nav a').forEach(function(a){ a.addEventListener('click', function(){ t.checked = false; }); });
})();
'''


def write(name, html):
    (OUT / name).write_text(html, encoding="utf-8")
    print("wrote", name, len(html))


# ================= ГЛАВНАЯ =================
POSTS = [
 dict(url="/markirovka-ii-kontenta.html", img="/assets/img/cover-markirovka-ii-kontenta.jpg", date="21 ноября 2026",
      title="Маркировка ИИ-контента в России: что требует закон и что делать бизнесу",
      text="Что говорит закон 243-ФЗ, когда вступают нормы о маркировке и нужно ли помечать ИИ-рекламу."),
 dict(url="/skolko-stoit-ii-rolik.html", img="/assets/img/cover-skolko-stoit-ii-rolik.jpg", date="21 ноября 2026",
      title="Сколько стоит ИИ-ролик в 2026 году",
      text="Сделать самому, фрилансер, ИИ-креатор или студия: из чего складывается цена и как не переплатить."),
 dict(url="/skolko-stoit-ii-avatar.html", img="/assets/img/cover-skolko-stoit-ii-avatar.jpg", date="21 ноября 2026",
      title="Сколько стоит создать ИИ-аватара для бизнеса",
      text="Подписка на платформу или под ключ, от чего зависит цена и когда цифровой двойник окупается."),
 dict(url="/ii-avatary-i-dipfejki-v-marketinge.html", img="/ii-avatary-cover.jpg", date="16 октября 2026",
      title="ИИ-аватары и дипфейки в маркетинге: тренд года или реальная экономия?",
      text="Цифровой двойник против живой съёмки: деньги, сроки, внедрение в воронку и правила работы с согласием."),
 dict(url="/zakaz-ii-reklamy-dlya-biznesa.html", img="/ai-reklama-cover.jpg", date="1 сентября 2026",
      title="Как заказать ИИ-рекламу для бизнеса и не слить бюджет",
      text="Как устроен ИИ-видеопродакшн, три частые ошибки заказчиков и критерии выбора подрядчика."),
]


def post_cards(n=None):
    return "\n".join(f'''   <a class="post" href="{p["url"]}"><div class="post__img"><img src="{p["img"]}" {('loading="eager" fetchpriority="high"' if i < 2 else 'loading="lazy"')} alt="{esc_attr(p["title"])}" title="{esc_attr(p["title"])}" width="1200" height="670"></div><div class="post__body"><span class="post__date">{p["date"]}</span><h3>{p["title"]}</h3><p>{p["text"]}</p></div></a>''' for i, p in enumerate(POSTS[:n]))


def crumbs(items):
    parts = ['<a href="/">Главная</a>']
    for name, href in items:
        parts.append(f'<a href="{href}">{name}</a>' if href else f'<span style="margin:0">{name}</span>')
    return '<nav class="crumbs" aria-label="Хлебные крошки">' + '<span>/</span>'.join(parts) + '</nav>'


def breadcrumb_schema(items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"}]
    for i, (n, u) in enumerate(items, 2):
        lst.append({"@type": "ListItem", "position": i, "name": n, "item": SITE + u})
    return {"@type": "BreadcrumbList", "itemListElement": lst}


# ================= ПОРТФОЛИО =================
def build_portfolio():
    title = "Портфолио ИИ-видео: реклама, аватары, дипфейк | Олег Вальд"
    desc = "Примеры работ AI-креатора Олега Вальда: рекламные ролики на нейросетях, ИИ-аватары, мини-сериал и промо-видео. Смотрите видео прямо на странице."
    schema = [breadcrumb_schema([("Портфолио", "/portfolio.html")]),
              {"@type": "CollectionPage", "name": "Портфолио ИИ-видео", "url": SITE + "/portfolio.html", "author": {"@id": SITE + "/#person"}},
              *works.videos_schema(SITE), PERSON]
    h = head(title, desc, "/portfolio.html", schema=schema) + header("portfolio")
    h += f'''<div class="page-hero"><div class="wrap">{crumbs([("Портфолио", None)])}
 <h1>Портфолио: ИИ-видео, реклама и аватары</h1>
 <p class="section__lead" style="margin:0">Открытые проекты с описанием задач. Часть работ сделана под NDA — их показываю лично по запросу.</p>
</div></div>
<section class="section section--white">
 <div class="wrap" style="max-width:900px">
  <h2>Контент-завод в работе</h2>
  <p>Конвейер массовой генерации я обкатываю на собственном проекте — коротких познавательных роликах про инфраструктуру, технику и науку. Статистика за 30 дней, на 30 ноября 2026 года:</p>
  <div class="table-wrap"><table class="compare">
   <tbody>
    <tr><td>Просмотров за месяц</td><td><b>2 599 469</b></td></tr>
    <tr><td>Уникальных зрителей</td><td>1 704 491</td></tr>
    <tr><td>Лучший ролик</td><td>1,4 млн просмотров, 15 тыс. отправок</td></tr>
    <tr><td>Вторая площадка за год</td><td>439,6 тыс. просмотров</td></tr>
   </tbody>
  </table></div>
  <p class="note" style="margin-top:0">Честно про эти цифры: такой охват даёт в первую очередь тема с высоким собственным спросом, а не автоматизация. Конвейер отвечает за другое — за то, что ролики выходят регулярно и в едином качестве. В нише услуг числа будут другими.</p>
 </div>
</section>
<section class="section">
 <div class="wrap">
''' + "\n".join(f'''  <article class="pf" id="{w["id"]}"><div class="split"><div><h2>{w["title"]}</h2><p class="tag">{w["tag"]}</p><p>{w["text"]}</p></div>{works.cards([c for c, _ in w["clips"]])}</div></article>''' for w in works.WORKS) + "\n" + "\n".join(f'''  <article class="pf" id="{c["id"]}"><div class="split"><h2>{c["title"]}</h2><div><p class="tag">{c["tag"]}</p><p>{c["text"]} {c["result"]}</p><p><a href="https://t.me/wald_video/{c["post"]}" target="_blank" rel="noopener">Смотреть в Telegram</a></p></div></div></article>''' for c in CASES) + f'''
  <div class="cta" style="margin-top:56px">
   <div><h2>Нужен похожий ролик?</h2><p>Опишите задачу в Telegram — пришлю расчёт и идеи в течение дня. Больше работ — в <a href="{TG_CH}" target="_blank" rel="noopener">канале с кейсами</a>.</p></div>
   <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
  </div>
 </div>
</section>
'''
    write("portfolio.html", h + FOOTER)


# ================= БЛОГ =================
def build_blog():
    title = "Блог об ИИ-видео и нейросетях для бизнеса | Олег Вальд"
    desc = "Статьи об ИИ-видео для бизнеса: как заказать рекламу на нейросетях, сколько стоят ИИ-аватары, видео для маркетплейсов, перевод роликов и внедрение ИИ."
    schema = [breadcrumb_schema([("Блог", "/blog.html")]),
              {"@type": "Blog", "name": "Блог об ИИ-видео и нейросетях", "url": SITE + "/blog.html", "author": {"@id": SITE + "/#person"},
               "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + p["url"]} for p in POSTS]},
              PERSON]
    h = head(title, desc, "/blog.html", schema=schema) + header("blog")
    h += f'''<div class="page-hero"><div class="wrap">{crumbs([("Блог", None)])}
 <h1>Блог об ИИ-видео и нейросетях</h1>
 <p class="section__lead" style="margin:0">Разборы, цены и кейсы: как бизнесу использовать ИИ-видео, аватары и дипфейки без лишних трат.</p>
</div></div>
<section class="section">
 <div class="wrap">
  <div class="posts">
{post_cards()}
  </div>
  <h2 style="margin-top:88px">Скоро в блоге</h2>
  <ul class="soon">
   <li>Как записывать видео без камеры: гайд для экспертов</li>
   <li>Сценарии и SMM-продвижение через нейросети</li>
  </ul>
 </div>
</section>
'''
    write("blog.html", h + FOOTER)


def author_box():
    return f'''<div class="author"><img src="/assets/img/oleg-wald.webp" width="72" height="72" alt="Олег Вальд" loading="lazy"><p><b>Олег Вальд</b> — AI-креатор. С 2023 года делает рекламные ролики, ИИ-аватары и видео на нейросетях для бизнеса, более 100 проектов. <a href="/portfolio.html">Портфолио</a> · <a href="{TG}" target="_blank" rel="noopener">Telegram</a></p></div>'''


def esc_attr(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def _img_size(rel):
    from PIL import Image
    with Image.open(OUT / rel.lstrip("/")) as im:
        return im.size


def add_figures(path, body):
    """Вставляет иллюстрации из figures.FIGS в конец нужных разделов статьи."""
    from figures import FIGS
    import re as _r
    imgs = []
    for f in FIGS.get(path, []):
        src = f.get("src") or f"/assets/img/ill/{f['slug']}.webp"
        w, h = _img_size(src)
        fig = (f'\n <figure class="figure"><a href="{src}" target="_blank" rel="noopener"><img src="{src}" width="{w}" height="{h}" loading="lazy" decoding="async" '
               f'alt="{esc_attr(f["alt"])}" title="{esc_attr(f["alt"])}"></a><figcaption>{f["cap"]}</figcaption></figure>\n')
        m = _r.search(r'<h2[^>]*>\s*' + _r.escape(f["after"]), body)
        assert m, (path, f["after"])
        nxt = _r.search(r'\n\s*<h2', body[m.end():])
        pos = m.end() + nxt.start() if nxt else len(body)
        body = body[:pos].rstrip() + fig + body[pos:]
        imgs.append({"@type": "ImageObject", "url": SITE + src, "width": w, "height": h, "caption": f["alt"]})
    return body, imgs


def article(path, title, desc, h1, date_iso, date_ru, mod_iso, cover, cover_alt, body, faq=None, read="", crumb=""):
    body, fig_imgs = add_figures(path, body)
    cw, ch = _img_size(cover)
    images = [{"@type": "ImageObject", "url": SITE + cover, "width": cw, "height": ch, "caption": cover_alt}] + fig_imgs
    if fig_imgs and mod_iso < "2026-12-08":
        mod_iso = "2026-12-08"
    schema = [breadcrumb_schema([("Блог", "/blog.html"), (crumb or h1, path)]),
              {"@type": "BlogPosting", "headline": h1, "description": desc, "image": images,
               "datePublished": date_iso, "dateModified": mod_iso, "inLanguage": "ru-RU",
               "author": {"@id": SITE + "/#person"}, "publisher": {"@id": SITE + "/#person"},
               "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + path}},
              PERSON]
    if faq:
        schema.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    extra = f'\n<meta property="og:image:width" content="{cw}">\n<meta property="og:image:height" content="{ch}">\n<meta property="og:image:alt" content="{esc_attr(cover_alt)}">'
    extra += f'\n<meta property="article:published_time" content="{date_iso}">\n<meta property="article:modified_time" content="{mod_iso}">\n<meta property="article:author" content="Олег Вальд">'
    h = head(title, desc, path, og_type="article", image=cover, schema=schema, extra=extra) + header("blog")
    mod_note = f' · обновлено {ru_date(mod_iso)}' if mod_iso != date_iso else ''
    h += f'''<article class="article">
 {crumbs([("Блог", "/blog.html"), (crumb or h1, None)])}
 <h1>{h1}</h1>
 <p class="meta"><span>Олег Вальд, AI-креатор</span><span>{date_ru}{mod_note}</span>{('<span>' + read + '</span>') if read else ''}</p>
 <img class="cover" src="{cover}" alt="{esc_attr(cover_alt)}" title="{esc_attr(cover_alt)}" width="{cw}" height="{ch}" fetchpriority="high">
{body}
{author_box()}
 <div class="cta" style="margin-bottom:0">
  <div><h2>Нужен ролик или аватар?</h2><p>Напишите в Telegram — пришлю расчёт в течение дня.</p></div>
  <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
 </div>
</article>
'''
    write(path.lstrip("/"), h + FOOTER)


MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def ru_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m)-1]} {y}"


def build_404():
    h = head("Страница не найдена — Олег Вальд, AI-креатор", "Такой страницы на сайте нет. Перейдите на главную, в портфолио или блог об ИИ-видео.", "/404.html", robots="noindex, follow") + header()
    h += f'''<section class="section"><div class="wrap" style="max-width:720px;text-align:center">
 <h1>Такой страницы нет</h1>
 <p class="section__lead" style="margin:0 auto 28px">Возможно, ссылка устарела. Вот куда можно перейти:</p>
 <p style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap">
  <a class="btn btn--ghost" href="/">Главная</a>
  <a class="btn btn--ghost" href="/portfolio.html">Портфолио</a>
  <a class="btn btn--ghost" href="/#uslugi">Цены</a>
  <a class="btn btn--ghost" href="/blog.html">Блог</a>
  <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
 </p>
</div></section>
'''
    write("404.html", h + FOOTER)


if __name__ == "__main__":
    (OUT / "assets/js").mkdir(parents=True, exist_ok=True)
    (OUT / "assets/js/site.js").write_text(SCRIPT_JS, encoding="utf-8")
    _src = pathlib.Path(__file__).resolve().parent
    (OUT / "assets/js/scene.js").write_text((_src / "scene.js").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "assets/css/site.css").write_text((_src / "fonts.css").read_text(encoding="utf-8") + (_src / "site-body.css").read_text(encoding="utf-8"), encoding="utf-8")
    import seo_new, seo_new2, seo_new3, seo_new4, services, gemini_articles
    POSTS[0:0] = seo_new.POSTS_NEW
    POSTS[0:0] = seo_new2.POSTS_NEW2
    POSTS[0:0] = seo_new3.POSTS_NEW3
    POSTS[0:0] = seo_new4.POSTS_NEW4
    POSTS[0:0] = gemini_articles.POSTS_GEMINI
    gemini_articles.register_figures()
    services.PAGES.append(seo_new.UGC_PAGE)
    services.PAGES.append(seo_new3.VNEDR_PAGE)
    for p in services.PAGES:
        if p["slug"] == "ii-avatar.html":
            p["articles"] = ["/kak-sozdat-ii-avatara.html"] + p["articles"]
        if p["slug"] == "kontent-zavod.html":
            p["articles"] = ["/kontent-plan-dlya-socsetej-ii-video.html"] + p["articles"]
        if p["slug"] == "lokalizaciya-video.html":
            p["articles"] = ["/ii-perevod-video.html"] + p["articles"]
        if p["slug"] == "ii-reklama.html":
            p["articles"] = ["/scenarij-dlya-video-nejrosetyu.html"] + p["articles"]
        if p["slug"] == "ii-reklama.html":
            p["articles"] = ["/kak-sdelat-reklamnyj-rolik-s-pomoshchyu-nejroseti.html", "/luchshie-nejroseti-dlya-sozdaniya-video.html"] + p["articles"]
        if p["slug"] == "video-dlya-marketplejsov.html":
            p["articles"] = ["/videooblozhka-ozon-wildberries.html", "/nejroset-dlya-sozdaniya-video-iz-foto.html", "/video-dlya-kartochki-tovara-ozon-wildberries.html", "/kak-sdelat-reklamnyj-rolik-s-pomoshchyu-nejroseti.html"] + p["articles"]
    import index_page; index_page.build(globals()); build_portfolio(); build_blog(); build_404()
    import articles
    articles.build(globals())
    articles.build_new(globals())
    seo_new.build(globals())
    seo_new2.build(globals())
    seo_new3.build(globals())
    seo_new4.build(globals())
    gemini_articles.build(globals())
    services.build(globals())
    import news as _news
    NEWS_SITEMAP = _news.build_news(globals())
    import re as _re, datetime as _dt
    _today = "2026-12-08"
    _skip = {"404.html"}
    _pages = sorted(f.name for f in OUT.glob("*.html") if f.name not in _skip and not f.name.startswith(("yandex_", "zen_", "google"))
                    and not _re.fullmatch(r"news(-page-\d+)?\.html", f.name))
    _prio = {"index.html": "1.0"}
    _urls = []
    for n in ["index.html"] + [x for x in _pages if x != "index.html"]:
        loc = SITE + "/" + ("" if n == "index.html" else n)
        _html = (OUT / n).read_text(encoding="utf-8")
        _imgs = []
        for _src in _re.findall(r'<img[^>]+src="(/(?:assets/img/(?:ill/|cover-|articles/)|ii-avatary|ai-reklama)[^"]+)"', _html):
            if _src not in _imgs:
                _imgs.append(_src)
        _ix = "".join(f"<image:image><image:loc>{SITE}{_s}</image:loc></image:image>" for _s in _imgs)
        _dm = _re.search(r'"dateModified":\s*"(\d{4}-\d{2}-\d{2})', _html)
        _lm = _dm.group(1) if _dm else _today
        _urls.append(f"  <url><loc>{loc}</loc><lastmod>{_lm}</lastmod>{_ix}</url>")
    from xml.sax.saxutils import escape as _xe
    for _e in NEWS_SITEMAP:
        _ix = "".join(f"<image:image><image:loc>{_i['loc']}</image:loc><image:title>{_xe(_i['title'])}</image:title>"
                      f"<image:caption>{_xe(_i['caption'])}</image:caption></image:image>" for _i in _e["images"])
        _urls.append(f"  <url><loc>{_e['loc']}</loc><lastmod>{_e['lastmod']}</lastmod>{_ix}</url>")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(_urls) + "\n</urlset>\n", encoding="utf-8")
    INDEXNOW_KEY = "7d3f9a1c5b2e48a6b0c4d8e1f2a37b59"
    (OUT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    # «ИИ-ролик» в заголовках не переносится по дефису
    for _f in [*OUT.glob("*.html"), *(OUT / "news").glob("*.html")]:
        _t = _f.read_text(encoding="utf-8")
        _n = _re.sub(r"<h([123])\b[^>]*>.*?</h\1>", lambda m: _re.sub(r"(?<![\w>])(ИИ-[А-Яа-яёЁ]+)(?![^<]*>)", r'<span class="nb">\1</span>', m.group(0)), _t, flags=_re.S)
        if _n != _t:
            _f.write_text(_n, encoding="utf-8")
    print("sitemap urls:", len(_urls))
