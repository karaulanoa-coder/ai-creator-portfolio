"""Главная страница в новой системе (taste-frontend-ru)."""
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
 ("/ii-reklama.html", "Отдельные сцены", "Сцена до 10 секунд — от 500 ₽, пакет из 5 сцен — от 2 200 ₽, из 10 — от 4 000 ₽.", "от 500 ₽"),
]


def build(g):
    SITE, TG, ICON, CTA = g["SITE"], g["TG"], g["ICON"], g["CTA"]
    PRICES, FAQ, CASES, POSTS, PERSON = g["PRICES"], g["FAQ"], g["CASES"], g["POSTS"], g["PERSON"]
    head, header, footer_inner, PAGE_END, write = g["head"], g["header"], g["footer_inner"], g["PAGE_END"], g["write"]

    title = "ИИ-видео на заказ: реклама, аватары, боты | Олег Вальд"
    desc = ("Рекламные ролики, ИИ-аватары, видео для маркетплейсов и контент-завод на нейросетях без съёмок. "
            "Ролик под ключ от 3 000 ₽. Более 100 проектов с 2023 года.")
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

    cases = "\n".join(
        f'   <li class="case glow"><span class="case__tag">{c["tag"]}</span><h3>{c["title"]}</h3><p>{c["text"]}</p>'
        f'<a class="link" href="https://t.me/wald_video/{c["post"]}" target="_blank" rel="noopener">Смотреть в Telegram</a></li>'
        for c in [CASES[2], CASES[1], CASES[3]])
    svc = "\n".join(f'   <li class="glow"><h3><a href="{u}">{t}</a></h3><span class="svc__price">{p}</span><p>{d}</p></li>'
                    for u, t, d, p in SVC_ROWS)
    faq = "\n".join(f'    <details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    side = "\n".join(f'    <li><a href="{p["url"]}">{p["title"]}</a><small>{p["date"]}</small></li>' for p in POSTS[:4])

    def fr(src, w=562, hh=999):
        return f'<div class="frame"><img src="{src}" width="{w}" height="{hh}" alt="" loading="lazy"></div>'
    strip_a = fr("/assets/img/work-vitamins-2.webp") + fr("/assets/img/strip-logo.webp") + fr("/assets/img/work-vitamins-hero.webp")
    strip_b = fr("/assets/img/strip-logo.webp") + fr("/assets/img/work-vitamins-hero.webp") + fr("/assets/img/work-vitamins-2.webp")
    h = head(title, desc, "/", schema=schema) + header()
    h += f'''<section class="hero" aria-labelledby="h1">
 <canvas class="hero__bg" aria-hidden="true"></canvas>
 <div class="wrap grid">
  <div class="hero__text">
   <h1 id="h1">ИИ-видео и реклама <span class="accent">для бизнеса</span></h1>
   <p class="lead">Делаю рекламные ролики, ИИ-аватары и видео для маркетплейсов без съёмочной группы. Сценарий, генерация и монтаж беру на себя.</p>
   <p class="fact">Ролик до 30 секунд — от 3 000 ₽. Расчёт стоимости в течение дня.</p>
   <div class="hero__cta">
    <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
    <a class="btn btn--ghost" href="#raboty">Смотреть работы</a>
   </div>
  </div>
  <div class="hero__media">
   <div class="film" aria-hidden="true"><div class="film__inner">
    <div class="film__col">{strip_a}{strip_a}</div>
    <div class="film__col">{strip_b}{strip_b}</div>
   </div></div>
   <div class="hero__main">
    <div class="frame" data-tg-frame="70">
     <img src="/assets/img/work-vitamins-hero.webp" width="562" height="999" alt="Кадр из ИИ-рекламы витаминов: сгенерированная героиня держит банку с продуктом" fetchpriority="high">
     <button class="play" type="button">{ICON["play"]}Смотреть ролик</button>
    </div>
   </div>
  </div>
 </div>
 <button class="motion-toggle" type="button" aria-pressed="false" data-motion-toggle>Остановить анимацию</button>
</section>

<section class="screen" id="raboty" aria-labelledby="h-works">
 <div class="wrap works2">
  <div class="works2__head"><h2 id="h-works">Работы. <span class="soft">Часть проектов под NDA, их показываю лично.</span></h2></div>
  <div class="works2__media">
   <div class="frame"><img src="/assets/img/work-vitamins-2.webp" width="562" height="999" loading="lazy" alt="Кадр из ИИ-рекламы витаминов: героиня показывает продукт, внизу субтитры"></div>
  </div>
  <ul class="works2__list">
{cases}
  </ul>
 </div>
</section>

<section class="screen screen--alt p2" id="uslugi" aria-labelledby="h-svc">
 <div class="wrap">
  <h2 id="h-svc">Услуги и цены</h2>
  <ul class="svc">
{svc}
  </ul>
  <p class="svc-note">Цена считается по сценам до 10 секунд. Итог зависит от сложности, числа правок и сроков, точную сумму называю после брифа.</p>
 </div>
</section>

<section class="screen p2" id="zavod" aria-labelledby="h-zavod">
 <div class="wrap">
  <h2 id="h-zavod">Контент-завод для ваших соцсетей</h2>
  <p class="lead">Подключаю ваш проект к своему конвейеру генерации. Вы согласуете темы, а ролики выходят на ваших площадках по графику.</p>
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
  <a class="btn btn--ghost" href="/kontent-zavod.html">Как устроен контент-завод</a>
 </div>
</section>

<section class="screen screen--alt" id="obo-mne" aria-labelledby="h-about">
 <div class="wrap about2">
  <div class="about2__photo"><img src="/assets/img/oleg-wald.webp" width="314" height="388" loading="lazy" alt="Олег Вальд, AI-креатор"></div>
  <div class="about2__text">
   <h2 id="h-about">Кто делает ролики</h2>
   <p class="lead">Олег Вальд, AI-креатор. С 2023 года сделал больше 50 проектов: рекламу, ИИ-аватары, промо для сервисов и арт-серии.</p>
   <h3 style="margin-top:28px">Как проходит работа</h3>
   <ol class="steps2">
    <li><b>Бриф</b><span>Вы пишете в Telegram о продукте и площадке</span></li>
    <li><b>Расчёт</b><span>В течение дня присылаю стоимость и план</span></li>
    <li><b>Производство</b><span>Сценарий, генерация сцен, монтаж и звук</span></li>
    <li><b>Сдача</b><span>Правки и файлы в нужных форматах</span></li>
   </ol>
   <p class="tools">Работаю в Runway, VEO, Kling, Midjourney, Stable Diffusion, Nano Banana и HeyGen.</p>
  </div>
 </div>
</section>

<section class="screen" id="faq" aria-labelledby="h-faq">
 <div class="wrap faq2">
  <div class="faq2__list">
   <h2 id="h-faq">Частые вопросы</h2>
   <div class="faq">
{faq}
   </div>
  </div>
  <div class="faq2__side">
   <h3>Статьи в блоге</h3>
   <ul class="side-list">
{side}
   </ul>
  </div>
 </div>
</section>

<section class="screen screen--alt" aria-labelledby="h-final">
 <div class="wrap final">
  <div>
   <h2 id="h-final">Расчёт стоимости ролика <span class="accent">за один день</span></h2>
   <p class="lead">Напишите в Telegram, что за продукт и для какой площадки нужен ролик. Пришлю цену, сроки и идеи.</p>
   <a class="btn btn--primary" href="{TG}" target="_blank" rel="noopener">{ICON["tg"]}{CTA}</a>
  </div>
  {footer_inner()}
 </div>
</section>
</main>
''' + PAGE_END
    write("index.html", h)
