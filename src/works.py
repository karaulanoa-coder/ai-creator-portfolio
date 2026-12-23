"""Работы с видео: тексты, ролики и разметка карточек. Файлы лежат в assets/video:
<id>-loop.mp4 (8 с, без звука, для 3D-монитора), <id>-full.mp4 (720p со звуком), <id>.webp (кадр)."""

PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.9l10-6.5a1 1 0 0 0 0-1.7l-10-6.5A1 1 0 0 0 8 5.5Z"/></svg>'

# id ролика: (название, чей он, секунды)
CLIPS = {
    "e1": ("Чтобы муж жил долго", "ИИ-эксперт, серия 1", 40),
    "e2": ("Сигналы тела", "ИИ-эксперт, серия 2", 49),
    "e3": ("Это не просто жир", "ИИ-эксперт, серия 3", 55),
    "e4": ("Волосы выпадают?", "ИИ-эксперт, серия 4", 53),
    "bmw": ("Что с машиной?", "ИИ-ведущий", 20),
    "ply": ("Доверил бы диагноз нейросети?", "ИИ-ведущий", 27),
    "jobs": ("ИИ в вакансиях", "ИИ-ведущий", 36),
    "s1": ("Ущерб есть. Вины — нет?", "Мини-сериал, серия 1", 55),
    "s2": ("Осложнение без ошибки?", "Мини-сериал, серия 2", 51),
    "s3": ("40 страниц", "Мини-сериал, серия 3", 56),
    "vit": ("Реклама мультивитаминов", "Реклама под ключ", 12),
    "bot": ("Реклама музыкального бота", "Промо-ролик", 44),
}

WORKS = [
    dict(id="med-avatars", title="Реалистичный ИИ-эксперт", tag="Максимальная реалистичность",
         text="Эксперт в кадре создан нейросетью, а смотрится как живой человек перед камерой. Четыре серии о здоровье.",
         clips=[("e1", "Серия 1"), ("e2", "Серия 2"), ("e3", "Серия 3"), ("e4", "Серия 4")]),
    dict(id="ii-vedushchij", title="ИИ-ведущий для коротких видео", tag="ИИ-аватары",
         text="Ведущий сгенерирован. Он говорит, а над ним идут кадры, графики и субтитры.",
         clips=[("bmw", "Машина"), ("ply", "Диагноз"), ("jobs", "Вакансии")]),
    dict(id="mini-serial", title="Мини-сериал для судмедэкспертов", tag="Серия роликов",
         text="Три серии об услугах компании: один герой, одно дело, каждая короче минуты.",
         clips=[("s1", "Серия 1"), ("s2", "Серия 2"), ("s3", "Серия 3")]),
    dict(id="vitamins", title="Реклама мультивитаминов", tag="Реклама под ключ",
         text="Рекламный креатив: сценарий, генерация визуальных образов и динамичный монтаж.",
         clips=[("vit", "Ролик")]),
    dict(id="music-bot", title="Реклама музыкального бота", tag="Промо-ролик",
         text="Героиня рассказывает о боте, показывает его в телефоне и слушает готовую песню.",
         clips=[("bot", "Ролик")]),
]

# Страница услуги: что показывает 3D-монитор в шапке и какие ролики стоят в примерах
SERVICE = {
    "kontent-zavod.html": (["bmw", "ply", "jobs"], ["bmw", "ply", "jobs", "s1"]),
    "video-dlya-marketplejsov.html": (["vit"], ["vit", "bot"]),
    "ii-reklama.html": (["vit", "s1", "bot"], ["vit", "bot", "s1", "s2"]),
    "ii-avatar.html": (["e1", "bmw", "e2"], ["e1", "e2", "e3", "e4"]),
    "lokalizaciya-video.html": (["e3", "jobs"], []),
    "dipfejk.html": (["fin"], []),
    "ugc-video.html": (["bot", "vit"], ["bot", "vit"]),
    "vnedrenie-ii-v-biznes.html": (["jobs", "bmw"], []),
}


def card(cid, h="b"):
    t, sub, sec = CLIPS[cid]
    return (f'<button class="vc" type="button" data-video="{cid}" data-title="{t}" aria-label="Смотреть ролик: {t}">'
            f'<span class="vc__box"><img src="/assets/video/{cid}.webp" width="540" height="960" loading="lazy" decoding="async" alt="Кадр из ролика «{t}»">'
            f'<span class="vc__play">{PLAY}0:{sec:02d}</span></span><b>{t}</b><small>{sub}</small></button>')


def cards(ids):
    return '<div class="vcards">' + "".join(card(i) for i in ids) + "</div>"


def slot(clips, ry=None):
    return f'<div class="slot" data-slot="hero" data-clips="{",".join(clips)}"></div>'


def videos_schema(site, date="2026-12-23"):
    return [{"@type": "VideoObject", "name": f"{t} — {sub}", "description": f"{sub}: пример работы AI-креатора Олега Вальда.",
             "thumbnailUrl": f"{site}/assets/video/{cid}.webp", "contentUrl": f"{site}/assets/video/{cid}-full.mp4",
             "uploadDate": f"{date}T09:00:00+03:00", "duration": f"PT{sec}S"} for cid, (t, sub, sec) in CLIPS.items()]
