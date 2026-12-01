"""Сценарий новеллы: узлы, персонажи, флаги, гости стрима.

Два типа узлов:
  * narration - только текст (мысли, воспоминания, описание). Листается Enter.
  * dialog    - реплика героя и варианты ответа.

Поля узла:
    day        - день (1..7)
    speaker    - ключ из CHARACTERS
    text       - текст; {если:флаг>=N|да|нет} подставляется при показе
    background - картинка из assets/bg
    position   - left / center / right
    live       - True, если идёт эфир (красная лампочка)
    narration  - True для узлов "просто текст"
    guests     - кто пришёл на стрим на этом узле
    choices    - список (подпись, id, флаги)
"""

CHARACTERS = {
    "system": {"name": "", "color": (150, 165, 195), "gift": False},
    "yuki": {"name": "ЮКИ", "color": (255, 120, 170), "gift": True},
    "sakura": {"name": "САКУРА", "color": (255, 170, 200), "gift": True},
    "kaito": {"name": "КАЙТО", "color": (127, 216, 255), "gift": True},
    "grandma": {"name": "БАБУШКА ХАРУ", "color": (255, 214, 140), "gift": False},
}

GUEST_NAMES = {"sakura": "САКУРА", "kaito": "КАЙТО", "grandma": "ХАРУ"}

SCRIPT = {
    # ---------------- знакомство ----------------
    "intro": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "Меня зовут Юки. Двадцать один год. Рост сто шестьдесят три, вес почти не считаю, потому что вру.",
        "background": "room",
        "choices": [],
        "next": "intro_a",
    },
    "intro_a": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "У меня четыреста подписчиков, старая камера, два микрофона и привычка не заканчивать эфир, пока не останется один зритель.",
        "background": "room",
        "choices": [],
        "next": "intro_b",
    },
    "intro_b": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "Живу один, в маленькой квартире на четвёртом этаже. Слева соседка, справа пусто. За окном идёт снег уже третьи сутки.",
        "background": "room",
        "choices": [],
        "next": "intro_c",
    },
    "intro_c": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "Я не герой. Я просто человек, который умеет говорить в пустоту и получать ответ.",
        "background": "room",
        "choices": [],
        "next": "intro_d",
    },
    "intro_d": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "Сегодня ночью должен был упасть конец света. Он не упал. Но телефон с утра ведёт себя так, будто всё-таки упал.",
        "background": "window",
        "choices": [],
        "next": "intro_e",
    },
    "intro_e": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "На экране: последний эфир сохранён. Удаление через двадцать четыре часа. Семь дней записи, которых я не помню.",
        "background": "window",
        "choices": [],
        "next": "intro_f",
    },
    "intro_f": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "И у меня есть один вечер, чтобы решить, что с этим делать. Или переписать заново. И позвать кого-то.",
        "background": "window",
        "choices": [],
        "next": "choose_guests",
    },

    # ---------------- кого зовём ----------------
    "choose_guests": {
        "day": 1,
        "speaker": "yuki",
        "text": "Телефон в руке. В контактах три человека, которых я мог бы позвать.\n"
                "Двух из них я видел последний раз давно.",
        "background": "room2",
        "position": "center",
        "choices": [
            ("Позвонить Сакуре", "call_sakura", ["sakura_in"]),
            ("Позвонить Кайто", "call_kaito", ["kaito_in"]),
            ("Позвонить бабушке Хару", "call_haru", []),
        ],
    },

    "call_sakura": {
        "day": 1,
        "speaker": "sakura",
        "text": "«...Юки? Ты правда звонишь сейчас?» Голос дрожит.\n"
                "Год назад мы поссорились из-за стримов. Она не спрашивает почему.",
        "background": "window",
        "position": "right",
        "guests": ["sakura"],
        "choices": [
            ("Извиниться и позвать на эфир", "sakura_yes", ["trust+2", "sakura_in"]),
            ("Сказать только «хотел услышать голос»", "sakura_maybe", ["trust+1"]),
        ],
    },
    "sakura_yes": {
        "day": 1,
        "speaker": "sakura",
        "text": "«Извиняешься через год?» Пауза. «Ладно. Приду. "
                "Только не заставляй говорить в микрофон.»",
        "background": "window",
        "position": "right",
        "guests": ["sakura"],
        "choices": [
            ("Пообещать, что микрофон будет выключен", "guests_done", ["sakura_in"]),
            ("Сказать, что без неё не справится", "guests_done", ["trust+1", "sakura_in"]),
        ],
    },
    "sakura_maybe": {
        "day": 1,
        "speaker": "sakura",
        "text": "«Просто голос? Ты всегда так говоришь, когда не хочешь говорить главное.»",
        "background": "window",
        "position": "right",
        "guests": ["sakura"],
        "choices": [
            ("Сказать главное: «Мне страшно»", "guests_done", ["trust+2", "sakura_in"]),
            ("Согласиться и попрощаться", "guests_done", []),
        ],
    },

    "call_kaito": {
        "day": 1,
        "speaker": "kaito",
        "text": "«Юки? Ты никогда не звонишь, только пишешь.»\n"
                "Кайто модерирует мой чат четвёртый год. Ни разу не просил ничего взамен.",
        "background": "city",
        "position": "left",
        "guests": ["kaito"],
        "choices": [
            ("Позвать его вести эфир вместе", "kaito_yes", ["trust_ka", "kaito_in"]),
            ("Спросить, как он сам", "kaito_how", ["trust_ka"]),
        ],
    },
    "kaito_yes": {
        "day": 1,
        "speaker": "kaito",
        "text": "«Вести? Я же модератор. Я даже не включаю камеру.»\n"
                "Слышно, как он улыбается в трубку.",
        "background": "city",
        "position": "left",
        "guests": ["kaito"],
        "choices": [
            ("Ответить: «Вот и включишь впервые»", "guests_done", ["kaito_in"]),
            ("Оставить его в чате, как раньше", "guests_done", []),
        ],
    },
    "kaito_how": {
        "day": 1,
        "speaker": "kaito",
        "text": "«Я в порядке. Просто не сплю третьи сутки. Только между нами.»",
        "background": "city",
        "position": "left",
        "guests": ["kaito"],
        "choices": [
            ("Сказать: «Ты важнее эфира»", "guests_done", ["trust_ka", "kaito_in"]),
            ("Пожелать спокойной ночи", "guests_done", []),
        ],
    },

    "call_haru": {
        "day": 1,
        "speaker": "grandma",
        "text": "«Юки? А фонари-то на площади включат?»\n"
                "Ей восемьдесят два. Живёт одна и не спрашивает про комету.",
        "background": "street",
        "position": "left",
        "guests": ["grandma"],
        "choices": [
            ("Пообещать, что фонарь загорится", "guests_done", ["lamp"]),
            ("Сказать правду: «Не знаю»", "guests_done", ["honest"]),
        ],
    },

    "guests_done": {
        "day": 1,
        "speaker": "system",
        "narration": True,
        "text": "Кто-то придёт. Кто-то нет. Это уже не изменится.\n\n"
                "Я включаю камеру.",
        "background": "room",
        "choices": [],
        "next": "stream_open",
    },

    # ---------------- стрим ----------------
    "stream_open": {
        "day": 2,
        "speaker": "yuki",
        "live": True,
        "text": "«Мы проживём эти семь дней вместе. Без выключения.»\n"
                "За час двенадцать тысяч зрителей. {если:sakura_in|Сакура пишет, что придёт|Сакура не отвечает}.",
        "background": "room",
        "position": "left",
        "choices": [
            ("Спросить у чата, кто ещё не спит", "day2_open", ["fame+1"]),
            ("Сразу начать говорить честно", "day2_open", ["trust_ka"]),
        ],
    },

    "day2_open": {
        "day": 2,
        "speaker": "kaito",
        "live": True,
        "text": "Кайто выходит на связь: «Юки, я в порядке, просто не высыпаюсь».\n"
                "Он держит чат четвёртый год и никогда не жаловался.",
        "background": "city",
        "position": "right",
        "guests": ["kaito"],
        "choices": [
            ("Написать: «Ты тоже важнее эфира»", "day3", ["trust_ka"]),
            ("Промолчать, чтобы не терять темп", "day3", ["fame+1"]),
        ],
    },

    "day3": {
        "day": 3,
        "speaker": "system",
        "narration": True,
        "text": "Третий день почти пустой. Кайто не пишет, Сакура не звонит.",
        "background": "window",
        "choices": [],
        "next": "day3_b",
    },
    "day3_b": {
        "day": 3,
        "speaker": "system",
        "narration": True,
        "text": "Я пересматриваю запись и замечаю то, чего не видел раньше. Как Кайто поправляет наушники на второй минуте. Как в углу кадра мелькает одна и та же тень. Как на сорок первой минуте я произношу что-то неразборчивое и кашляю.",
        "background": "window",
        "choices": [],
        "next": "day3_choice",
    },
    "day3_choice": {
        "day": 3,
        "speaker": "kaito",
        "text": "В записи Кайто пишет в личку: «Юки, я не сплю третьи сутки».",
        "background": "window",
        "position": "right",
        "guests": ["kaito"],
        "choices": [
            ("Ответить сейчас, пока не поздно", "duo_talk", ["trust_ka"]),
            ("Решить, что справится сам", "duo_talk", ["fame+2"]),
        ],
    },

    "duo_talk": {
        "day": 4,
        "speaker": "system",
        "narration": True,
        "text": "Сакура и Кайто сидели по разные стороны камеры и впервые разговаривали без меня.\n\n«Ты правда четыре года держишь этот чат?»\n«Кто-то же должен».\n\n«Ему повезло».\n«Не ему. Нам», сказал Кайто и выключил камеру.",
        "background": "city",
        "guests": ["sakura", "kaito"],
        "choices": [],
        "next": "day4",
    },
    "day4": {
        "day": 4,
        "speaker": "kaito",
        "live": True,
        "text": "Чат разрывается от споров. Кайто банит троллей и пишет: «Юки, я больше не могу».",
        "background": "city",
        "position": "right",
        "guests": ["kaito"],
        "choices": [
            ("Погасить эфир и позвонить ему лично", "day5", ["kept_kaito"]),
            ("Просить продержаться ещё одну ночь", "day5", ["fame+1"]),
        ],
    },

    "day5": {
        "day": 5,
        "speaker": "system",
        "narration": True,
        "text": "Снег забил вентиляцию. Свет мигал всю ночь.",
        "background": "window",
        "choices": [],
        "next": "day5_b",
    },
    "day5_b": {
        "day": 5,
        "speaker": "system",
        "narration": True,
        "text": "Сакура сидела на подоконнике в моём свитере и листала телефон. На экране была наша старая переписка. Ту самую, из-за которой мы не разговаривали год. Она её не закрывала.",
        "background": "window",
        "choices": [],
        "next": "day5_choice",
    },
    "day5_choice": {
        "day": 5,
        "speaker": "sakura",
        "text": "«Ты знал, что я тогда плакала? Не из-за стрима. "
                "Из-за того, что ты выбрал их вместо меня».",
        "background": "window",
        "position": "left",
        "guests": ["sakura"],
        "choices": [
            ("Сказать: «Я выбирал не их. Я прятался»", "day6_street", ["trust+2"]),
            ("Промолчать и включить эфир", "day6_quiet", ["fame+1"]),
        ],
    },

    "day6_street": {
        "day": 6,
        "speaker": "yuki",
        "live": True,
        "text": "Связь падает. Я стою на площади с телефоном на 3G. "
                "Четыреста зрителей, не двадцать тысяч.\n"
                "Вот тут и выясняется, что важно.",
        "background": "street",
        "position": "center",
        "guests": ["sakura", "kaito", "grandma"],
        "choices": [
            ("Позвать всех пройти последние метры вместе", "finale", ["street"]),
            ("Вернуться домой и доделать эфир", "finale", []),
        ],
    },
    "day6_quiet": {
        "day": 6,
        "speaker": "yuki",
        "live": True,
        "text": "Сакура сидит рядом, свет монитора потух. Я выключаю стрим.\n"
                "Каким будет последнее действие недели?",
        "background": "room2",
        "position": "left",
        "guests": ["sakura"],
        "choices": [
            ("Зажечь фонарь на площади, как обещал", "finale", ["lamp_on"]),
            ("Провести последний эфир до финальной минуты", "finale", ["last_live"]),
        ],
    },

    "finale": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Последний день. Утро седьмого.",
        "background": "room2",
        "choices": [],
        "next": "day7_b",
    },
    "day7_b": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Я проснулся от того, что кто-то на кухне гремел чашками. Юки не живёт один уже три дня. В квартире пахло какао и немного снегом.",
        "background": "room2",
        "choices": [],
        "next": "day7_c",
    },
    "day7_c": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "До полуночи оставалось четырнадцать часов. Запись надо было либо выложить, либо стереть. Третьего варианта не было.",
        "background": "room2",
        "choices": [],
        "next": "day7_d",
    },
    "day7_d": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Снег шёл так же, как в записи. Я подумал: если это последний день, хочу провести его не в одиночку. Тогда я позвал всех, кто был рядом.",
        "background": "room2",
        "choices": [],
        "next": "ending_pick",
    },
    "ending_pick": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "",
        "background": "street",
        "choices": [],
        "ending_by_flags": True,
    },

    # ---------------- концовки ----------------
    "ending_star_p1": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "ФИНАЛ. СНЕГ И ЗВЁЗДЫ",
        "background": "street",
        "choices": [],
        "next": "ending_star_p2"
    },
    "ending_star_p2": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Фонарь на площади загорелся в 23:59. За минуту до полуночи. Бабушка Хару стояла под ним в шарфе, который вязала ещё зимой, и смотрела вверх.",
        "background": "street",
        "choices": [],
        "next": "ending_star_p3"
    },
    "ending_star_p3": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Кайто вёл чат до утра. Удалял троллей, отвечал на донаты и однажды написал «я устал». Ему ответили сорок тысяч «мы рядом».",
        "background": "street",
        "choices": [],
        "next": "ending_star"
    },
    "ending_star": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "К утру эфир смотрело двести тысяч человек. Комету никто не остановил. Просто кто-то впервые за долгое время не остался один. Запись до сих пор в сети.",
        "background": "street",
        "guests": ["sakura", "kaito"],
        "choices": []
    },
    "ending_quiet_p1": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "ФИНАЛ. ТИХИЙ СНЕГ",
        "background": "window",
        "choices": [],
        "next": "ending_quiet_p2"
    },
    "ending_quiet_p2": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Мы выключили всё, кроме чайника. Сакура сидела на полу в моей куртке, и мы говорили четыре часа. О ссоре, о том, кто был прав, и о том, что это уже неважно.",
        "background": "window",
        "choices": [],
        "next": "ending_quiet_p3"
    },
    "ending_quiet_p3": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "За окном падал снег. Тот самый, который в записи шёл все семь дней. Она уснула, я выключил телефон и впервые за неделю услышал тишину без уведомлений.",
        "background": "window",
        "choices": [],
        "next": "ending_quiet"
    },
    "ending_quiet": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Конец света не пришёл. Пришло утро. Обычное, серое, с холодным чаем. Иногда это и есть счастливый финал.",
        "background": "window",
        "position": "center",
        "guests": ["sakura"],
        "choices": []
    },
    "ending_bridge_p1": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "ФИНАЛ. МОСТ",
        "background": "city",
        "choices": [],
        "next": "ending_bridge_p2"
    },
    "ending_bridge_p2": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Кайто и Сакура остались в эфире до последней секунды. Кайто в наушниках, из своей квартиры на другом конце города. Сакура рядом, плечом к плечу со мной.",
        "background": "city",
        "choices": [],
        "next": "ending_bridge_p3"
    },
    "ending_bridge_p3": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Никто не сказал ничего важного. Просто три человека в одном кадре смотрели, как светлеет за окном.",
        "background": "city",
        "choices": [],
        "next": "ending_bridge"
    },
    "ending_bridge": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Через месяц запись набрала миллион двести тысяч просмотров. Под ней один комментарий, который закрепили: «Если мы выжили, значит, стоило». Мир не спасён. Мост между людьми восстановлен.",
        "background": "city",
        "position": "center",
        "guests": ["sakura", "kaito"],
        "choices": []
    },
    "ending_bad_p1": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "ФИНАЛ. НУЛЕВОЙ ЗРИТЕЛЬ",
        "background": "room",
        "choices": [],
        "next": "ending_bad_p2"
    },
    "ending_bad_p2": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Эфир шёл до последней секунды. Двадцать тысяч имён в чате, двадцать тысяч чужих страхов и ни одного звонка из этого списка.",
        "background": "room",
        "choices": [],
        "next": "ending_bad_p3"
    },
    "ending_bad_p3": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Кайто написал в полночь: «Юки, ты как?». Сообщение осталось непрочитанным. Сакура не написала вообще.",
        "background": "room",
        "choices": [],
        "next": "ending_bad"
    },
    "ending_bad": {
        "day": 7,
        "speaker": "system",
        "narration": True,
        "text": "Когда сервер упал, счётчик показал ноль. В комнате стало очень тихо. Я прожил неделю вслух и так и не нашёл, с кем можно было молчать. Комета прошла мимо. Утро наступило. Оно просто было пустым.",
        "background": "room",
        "position": "center",
        "guests": [],
        "choices": []
    },
}

START_NODE = "intro"
TOTAL_DAYS = 7

ENDING_RULES = [
    ("ending_star", "lamp_on OR street"),
    ("ending_bridge", "kept_kaito AND sakura_in"),
    ("ending_quiet", "trust>=2"),
    ("ending_bad", "fame>=3"),
]
DEFAULT_ENDING = "ending_star"
