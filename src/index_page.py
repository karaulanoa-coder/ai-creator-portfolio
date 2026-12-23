"""Главная страница: 3D-монитор ведёт через секции (src/scene.js)."""
import re


def si_icon(name, color):
    svg = open(__import__("pathlib").Path(__file__).resolve().parent.parent / "assets/icons" / f"{name}.svg", encoding="utf-8").read()
    path = re.search(r'<path d="([^"]+)"', svg).group(1)
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#{color}" d="{path}"/></svg>'


SVC_ROWS = [
 ("/ii-reklama.html", "Рекламный ролик под ключ", "Сценарий, 10–12 сцен, монтаж, субтитры, музыка. До 30 секунд, для таргета и коротких видео.", "от 3 000 ₽"),
 ("/ii-avatar.html", "ИИ-аватар и цифровой двойник", "Модель обучается на вашем коротком видео. В цену входят 5 роликов до 60 секунд.", "от 15 000 ₽"),
 ("/video-dlya-marketplejsov.html", "Видео для маркетплейсов", "Видеообложки и ролики для карточек Wildberries, Ozon и Яндекс Маркета по фото товара.", "от 500 ₽ за сцену"),
 ("/kontent-zavod.html", "Контент-завод", "Регулярный выпуск и публикация роликов для ваших соцсетей на моём конвейере.", "по брифу"),
 ("/lokalizaciya-video.html", "Локализация видео", "Перевод ролика на другой язык вашим голосом, с подгонкой губ под новую речь.", "от 2 000 ₽"),
 ("/vnedrenie-ii-v-biznes.html", "Внедрение ИИ и боты", "ИИ-бот отвечает клиентам вашими материалами и собирает заявки, контент выходит по расписанию.", "от 30 000 ₽"),
]


def build(g):
    SITE, TG, ICON, CTA = g["SITE"], g["TG"], g["ICON"], g["CTA"]
    PRICES, FAQ, CASES, POSTS, PERSON = g["PRICES"], g["FAQ"], g["CASES"], g["POSTS"], g["PERSON"]
    head, header, footer_inner, PAGE_END, write = g["head"], g["header"], g["footer_inner"], g["PAGE_END"], g["write"]

    title = "ИИ-видео на заказ: реклама, аватары, боты | Олег Вальд"
    desc = ("Рекламные ролики, ИИ-аватары, видео для маркетплейсов и контент-завод на нейросетях без съёмок. "
            "Ролик под ключ от 3 000 ₽. Больше 50 проектов с 2023 года.")
    offers = [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n},
               "priceSpecification": {"@type": "PriceSpecification",
                                      "minPrice": p.replace("от ", "").replace(" ₽", "").replace(" ", ""),
                                      "priceCurrency": "RUB"}} for n, _, p in PRICES]
    schema = [PERSON,
              {"@type": "ProfessionalService", "@id": SITE + "/#service",
               "name": "Олег Вальд — ИИ-видео и реклама на нейросетях", "url": SITE + "/",
               "image": SITE + "/assets/img/og-cover.jpg", "logo": SITE + "/icon-512.png",
               "priceRange": "от 500 ₽", "areaServed": {"@type": "Country", "name": "Россия"},
               "address": {"@type": "PostalAddress", "addressLocality": "Москва", "addressCountry": "RU"},
               "founder": {"@id": SITE + "/#person"},
               "serviceType": ["Генерация видео нейросетями", "Рекламные ролики на ИИ", "Контент-завод",
                               "Видео для маркетплейсов", "Создание ИИ-аватаров", "Локализация видео", "Дипфейк на заказ"],
               "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Услуги ИИ-видеопродакшна", "itemListElement": offers}},
              {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Олег Вальд — AI-креатор",
               "inLanguage": "ru-RU", "publisher": {"@id": SITE + "/#person"}},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
                                                   "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]

    works, SCENE = g["works"], g["SCENE"]

    def case(i, w):
        on = i == 0
        clips = "".join(f'<button type="button" data-clip="{c}" aria-pressed="false">{n}</button>' for c, n in w["clips"])
        return (f'   <div class="c{" on" if on else ""}"><button class="hd" type="button" aria-expanded="{"true" if on else "false"}"><h3>{w["title"]}</h3><span>{w["tag"]}</span></button>'
                f'<div><div><p>{w["text"]}</p><div class="ch" role="group" aria-label="Ролики на мониторе"{"" if len(w["clips"]) > 1 else " hidden"}>{clips}</div>'
                f'<button class="full" type="button">Смотреть целиком со звуком</button></div></div></div>')
    cases = "\n".join(case(i, w) for i, w in enumerate(works.WORKS))
    svc = "\n".join(f'   <div class="r"><h3><a href="{u}">{t}</a></h3><b>{p}</b><p>{d}</p></div>' for u, t, d, p in SVC_ROWS)
    faq = "\n".join(f'    <details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    side = "\n".join(f'    <li><a href="{p["url"]}">{p["title"]}</a><small>{p["date"]}</small></li>' for p in POSTS[:5])

    h = head(title, desc, "/", schema=schema, body="home has3d") + header(scene=True)
    h += f'''<section class="hero" aria-labelledby="h1"><div class="wrap">
 <div class="slot" data-slot="hero" data-clips="e1,s1,bmw,bot"></div>
 <div class="hero__text">
  <h1 id="h1">ИИ-видео и&nbsp;реклама для&nbsp;бизнеса</h1>
  <p class="lead">Рекламные ролики, ИИ-аватары и видео для маркетплейсов без съёмочной группы. Сценарий, генерация и монтаж беру на себя.</p>
  <div class="hero__cta"><a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{CTA}</a><a class="btn" href="#raboty">Смотреть работы</a></div>
  <p class="fact">Ролик до 30 секунд — от 3 000 ₽. Расчёт в течение дня.</p>
 </div>
</div></section>

<section id="sloi" aria-labelledby="h-layers"><div class="pin"><div class="wrap">
 <div class="slot" data-slot="layers"></div>
 <h2 class="sec-h" id="h-layers">Ролик по слоям</h2>
 <p class="in">Всё, что обычно делает съёмочная группа, собираю один. Вот из чего складывается готовое видео.</p>
 <ol class="st">
  <li><h3>Сценарий</h3><p>Короткий текст с хуком, разбитый на сцены до 10 секунд</p></li>
  <li><h3>Генерация</h3><p>Кадры и движение в Runway, VEO, Kling, HeyGen</p></li>
  <li><h3>Монтаж</h3><p>Сборка сцен, ритм, вертикальный формат</p></li>
  <li><h3>Субтитры и звук</h3><p>Озвучка, музыка и текст в кадре</p></li>
 </ol>
</div></div></section>

<section id="raboty" aria-labelledby="h-works"><div class="pin"><div class="wrap">
 <div class="slot" data-slot="works"></div>
 <div class="wl"><h2 class="sec-h" id="h-works">Работы</h2><p>Часть проектов под NDA, их показываю лично. Остальное — в <a href="/portfolio.html">портфолио</a>.</p>
  <div class="cs">
{cases}
  </div>
 </div>
</div></div></section>

<section id="uslugi" aria-labelledby="h-svc"><div class="wrap">
 <h2 class="sec-h" id="h-svc">Услуги и цены</h2>
 <div class="prices">
  <div>
{svc}
  </div>
  <div class="pult"><div class="slot" data-slot="console"></div>
   <fieldset><legend>Пакет отдельных сцен</legend><div class="pk"><label><input type="radio" name="pk" id="pk1" value="0">1 сцена</label><label><input type="radio" name="pk" id="pk5" value="1" checked>5 сцен</label><label><input type="radio" name="pk" id="pk10" value="2">10 сцен</label></div></fieldset>
   <p class="sum" aria-live="polite" id="sum">Пять сцен до 10 секунд — от 2 200 ₽, это 440 ₽ за сцену.</p>
   <p class="sum">Итог зависит от сложности, числа правок и сроков. Точную сумму называю после брифа.</p>
  </div>
 </div>
</div></section>

<section class="band band--sage" id="zavod" aria-labelledby="h-zavod"><div class="wrap">
 <h2 class="sec-h" id="h-zavod" style="max-width:12em">Контент-завод для ваших соцсетей</h2>
 <p class="lead" style="margin:24px 0 0">Подключаю ваш проект к своему конвейеру генерации. Вы согласуете темы, а ролики выходят на ваших площадках по графику.</p>
 <ol class="flow">
  <li><b>Темы</b><span>Рубрики и форматы под вашу аудиторию</span></li>
  <li><b>Сценарии</b><span>Короткий текст с хуком на каждый ролик</span></li>
  <li><b>Генерация</b><span>Серия в одном стиле: персонаж, аватар или сюжеты</span></li>
  <li><b>Монтаж</b><span>Субтитры, музыка, вертикальный формат</span></li>
  <li><b>Публикация</b><span>Выход роликов по согласованному графику</span></li>
 </ol>
 <p class="platforms">Площадки:
  <span>{si_icon("tiktok", "000000")}TikTok</span>
  <span>{si_icon("instagram", "FF0069")}Instagram*</span>
  <span>{si_icon("youtube", "FF0000")}YouTube Shorts</span>
  <span>{si_icon("vk", "0077FF")}VK Клипы</span>
  <span>{si_icon("telegram", "26A5E4")}Telegram</span>
 </p>
 <a class="btn" href="/kontent-zavod.html">Как устроен контент-завод</a>
</div></section>

<section class="band" id="obo-mne" aria-labelledby="h-about"><div class="wrap split">
 <div class="photo"><img src="/assets/img/oleg-wald.webp" width="314" height="388" loading="lazy" alt="Олег Вальд, AI-креатор"></div>
 <div>
  <h2 class="sec-h" id="h-about">Кто делает ролики</h2>
  <p class="lead" style="margin:24px 0 0">Олег Вальд, AI-креатор. С 2023 года сделал больше 50 проектов: рекламу, ИИ-аватары, промо для сервисов и арт-серии.</p>
  <ol class="steps" style="margin-top:56px">
   <li><b>Бриф</b><span>Вы пишете в Telegram о продукте и площадке</span></li>
   <li><b>Расчёт</b><span>В течение дня присылаю стоимость и план</span></li>
   <li><b>Производство</b><span>Сценарий, генерация сцен, монтаж и звук</span></li>
   <li><b>Сдача</b><span>Правки и файлы в нужных форматах</span></li>
  </ol>
  <p class="note">Работаю в Runway, VEO, Kling, Midjourney, Stable Diffusion, Nano Banana и HeyGen.</p>
 </div>
</div></section>

<section class="band" id="faq" aria-labelledby="h-faq" style="padding-top:0"><div class="wrap split" style="grid-template-columns:minmax(0,7fr) minmax(0,4fr)">
 <div><h2 id="h-faq">Частые вопросы</h2>
  <div class="faq">
{faq}
  </div>
 </div>
 <div><h2>Статьи в блоге</h2>
  <ul class="side-list">
{side}
  </ul>
 </div>
</div></section>

<section class="final" aria-labelledby="h-final"><div class="wrap">
 <div class="slot" data-slot="final"></div>
 <div class="hero__text"><h2 id="h-final">Расчёт ролика в&nbsp;течение дня</h2>
  <p class="lead">Напишите в Telegram, что за продукт и для какой площадки нужен ролик. Пришлю цену, сроки и идеи.</p>
  <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{CTA}</a></div>
</div></section>
'''
    write("index.html", h + g["FOOTER"].replace("</body>", SCENE + "</body>"))
