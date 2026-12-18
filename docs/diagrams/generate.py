"""Generate editable, deterministic SVG diagrams. Run with Python 3."""
from pathlib import Path
from xml.etree import ElementTree as E

OUT = Path(__file__).parent
INK = "#263b30"
GREEN = "#315d45"
PALE = "#e9f1e7"
BLUE = "#e7f0f7"
GOLD = "#fff1d2"
WHITE = "#ffffff"


class Drawing:
    def __init__(self, width, height, title):
        self.root = E.Element("svg", xmlns="http://www.w3.org/2000/svg",
                              viewBox=f"0 0 {width} {height}", role="img")
        E.SubElement(self.root, "title").text = title
        defs = E.SubElement(self.root, "defs")
        marker = E.SubElement(defs, "marker", id="arrow", markerWidth="9", markerHeight="9",
                              refX="8", refY="4", orient="auto", markerUnits="strokeWidth")
        E.SubElement(marker, "path", d="M0 0 L8 4 L0 8 Z", fill=GREEN)
        self.rect(0, 0, width, height, WHITE, stroke="none")
        self.text(24, 34, title, size=22, weight="bold", anchor="start")

    def rect(self, x, y, w, h, fill=PALE, stroke=GREEN, radius=7, dash=None):
        attrs = dict(x=str(x), y=str(y), width=str(w), height=str(h), rx=str(radius),
                     fill=fill, stroke=stroke, **{"stroke-width": "1.6"})
        if dash:
            attrs["stroke-dasharray"] = dash
        E.SubElement(self.root, "rect", attrs)

    def text(self, x, y, lines, size=15, weight="normal", anchor="middle", fill=INK):
        if isinstance(lines, str):
            lines = [lines]
        node = E.SubElement(self.root, "text", x=str(x), y=str(y), fill=fill,
                            **{"font-family": "Arial, DejaVu Sans, sans-serif", "font-size": str(size),
                               "font-weight": weight, "text-anchor": anchor})
        for i, line in enumerate(lines):
            E.SubElement(node, "tspan", x=str(x), dy="0" if i == 0 else str(size + 4)).text = line

    def box(self, x, y, w, h, label, fill=PALE):
        self.rect(x, y, w, h, fill)
        lines = label if isinstance(label, list) else [label]
        self.text(x + w / 2, y + h / 2 - (len(lines) - 1) * 9 + 5, lines, weight="bold")

    def line(self, points, label=None, at=None, dash=None, arrow=True):
        attrs = {"points": " ".join(f"{x},{y}" for x, y in points), "fill": "none",
                 "stroke": GREEN, "stroke-width": "1.8", "stroke-linejoin": "round"}
        if arrow:
            attrs["marker-end"] = "url(#arrow)"
        if dash:
            attrs["stroke-dasharray"] = dash
        E.SubElement(self.root, "polyline", attrs)
        if label and at:
            self.text(*at, label, size=13)

    def circle(self, x, y, r, label, end=False):
        E.SubElement(self.root, "circle", cx=str(x), cy=str(y), r=str(r), fill=WHITE,
                     stroke=GREEN, **{"stroke-width": "3" if end else "1.8"})
        if label:
            self.text(x, y + 5, label, size=12)

    def diamond(self, x, y, r, label):
        E.SubElement(self.root, "polygon", points=f"{x},{y-r} {x+r},{y} {x},{y+r} {x-r},{y}",
                     fill=GOLD, stroke=GREEN, **{"stroke-width": "1.8"})
        self.text(x, y + 4, label, size=12, weight="bold")

    def save(self, name):
        E.ElementTree(self.root).write(OUT / (name + ".svg"), encoding="utf-8", xml_declaration=True)


d = Drawing(1100, 650, "M1 · Ментальная карта хозяйства")
d.box(405, 270, 290, 76, ["Информационная система", "«Моё хозяйство»"])
branches = [
    (35, 75, ["Пользователи", "Владелец · управляющий", "Наблюдатель"]),
    (35, 235, ["Функции", "Объекты · склад · финансы", "Задачи · мониторинг"]),
    (35, 395, ["Данные", "Хозяйство · объект", "Показание · операция"]),
    (775, 75, ["Процессы", "Учёт объектов", "Проверка показаний"]),
    (775, 235, ["Источники", "Ручной ввод", "Каталог администратора"]),
    (775, 395, ["Ограничения", "Изоляция хозяйств", "Ручные измерения"]),
]
for x, y, label in branches:
    d.box(x, y, 290, 105, label, BLUE)
    d.line([(405 if x < 400 else 695, 308), (350 if x < 400 else 750, 308),
            (350 if x < 400 else 750, y + 52), (325 if x < 400 else 775, y + 52)], arrow=False)
d.save("mind-map")

# IDEF0: boundary arrows use the same names at parent and child levels.
d = Drawing(1500, 670, "A−0 · Контекст IDEF0 · Вести учёт хозяйства")
d.box(510, 255, 430, 145, ["A0", "Вести учёт хозяйства"])
d.line([(55, 315), (510, 315)], ["Учётные данные, записи,", "показания, запросы, каталог"], (265, 265))
d.line([(725, 115), (725, 255)], ["Правила доступа, учёта,", "пороги и правила каталога"], (725, 78))
d.line([(940, 315), (1440, 315)], ["Сессия, списки, баланс,", "статусы, уведомления, каталог"], (1190, 265))
d.line([(725, 555), (725, 400)], ["Пользователи, администратор,", "Django, база данных"], (725, 585))
d.save("idef0-context")

d = Drawing(1550, 1000, "A0 · Функциональная декомпозиция")
# Blocks occupy separate levels to keep ICOM arrows legible.
for x, y, title, control, mechanism in [
    (230, 185, ["A1", "Проверять доступ"], "Правила доступа", "Django / БД"),
    (900, 185, ["A2", "Вести учёт"], "Правила учёта", "Django / БД"),
    (230, 680, ["A3", "Оценивать состояние"], "Пороги и сроки", "Django / БД"),
    (900, 680, ["A4", "Подбирать каталог"], "Правила каталога", "Django / БД")]:
    d.box(x, y, 300, 110, title)
    cx = x + 150
    d.line([(cx, y - 70), (cx, y)], control, (cx + 95, y - 43))
    d.line([(cx, y + 165), (cx, y + 110)], mechanism, (cx + 78, y + 150))
d.line([(30, 240), (230, 240)], "Учётные данные", (130, 225))
d.line([(530, 210), (680, 210)], "Сессия", (605, 195))
d.line([(530, 255), (650, 255), (650, 95), (1000, 95), (1000, 185)],
       "Контекст доступа", (820, 85))
d.line([(690, 265), (900, 265)], "Записи и запросы", (790, 250))
d.line([(1200, 210), (1510, 210)], ["Списки, баланс,", "статусы"], (1370, 170))
d.line([(1200, 255), (1300, 255), (1300, 520), (140, 520), (140, 725), (230, 725)],
       "Сроки задач из A2", (440, 510))
d.line([(1200, 280), (1420, 280), (1420, 590), (810, 590), (810, 745), (900, 745)],
       "Категории объектов из A2", (1130, 580))
d.line([(25, 765), (230, 765)], "Показания", (120, 750))
d.line([(530, 735), (710, 735)], "Уведомления", (620, 720))
d.line([(705, 765), (900, 765)], "Каталог / запрос", (803, 790))
d.line([(1200, 735), (1510, 735)], "Подборка / каталог", (1360, 720))
d.text(775, 955, "A2 детализирован на A2. Подписанные внутренние потоки связывают функции.")
d.save("idef0-a0")

d = Drawing(1400, 850, "A2 · Декомпозиция учёта")
for y, label, inp, out, control in [
    (115, ["A21", "Учитывать объекты"], "Записи объектов", ["Реестр,", "категории"], "Правила количества"),
    (355, ["A22", "Учитывать финансы"], "Финансовые операции", ["Доходы, расходы,", "баланс"], "Правила сумм"),
    (595, ["A23", "Учитывать задачи"], "Задачи и сроки", ["Статусы,", "сроки"], "Правила статусов")]:
    d.box(500, y, 360, 100, label)
    d.line([(55, y + 50), (500, y + 50)], inp, (275, y + 35))
    d.line([(860, y + 50), (1345, y + 50)], out, (1100, y + 15))
    d.line([(680, y - 58), (680, y)], control, (795, y - 22))
    d.line([(680, y + 155), (680, y + 100)], "Django / БД", (760, y + 147))
d.save("idef0-a2")

d = Drawing(1400, 600, "D0 · Контекст DFD")
d.box(35, 205, 235, 105, ["E1", "Пользователь"], BLUE)
d.box(560, 195, 280, 125, ["P0", "Моё хозяйство"])
d.box(1130, 205, 235, 105, ["E2", "Администратор"], BLUE)
d.line([(270, 230), (560, 230)], ["Учётные данные, записи,", "показания, запросы"], (415, 180))
d.line([(560, 285), (270, 285)], ["Сессия, списки, баланс,", "уведомления, подборка"], (415, 345))
d.line([(1130, 230), (840, 230)], "Изменения каталога", (985, 210))
d.line([(840, 285), (1130, 285)], "Данные каталога", (985, 315))
d.text(700, 490, "E1 и E2 — внешние участники. P0 — граница системы.")
d.save("dfd-context")

d = Drawing(1450, 1200, "D1 · Потоки данных системы")
rows = [
    (65, ["1", "Доступ"], "Учётные данные", "Сессия / роль"),
    (330, ["2", "Учёт"], "Записи / запросы", "Списки / баланс / статусы"),
    (595, ["3", "Мониторинг"], "Показания / запрос", "История / уведомления"),
    (860, ["4", "Каталог"], "Запрос подборки", "Подборка субсидий"),
]
for y, title, inp, out in rows:
    d.rect(18, y, 1414, 245, WHITE, stroke="#d4dfd5", radius=4)
    if y == 860:
        d.box(35, y + 10, 205, 75, ["E2", "Администратор"], BLUE)
        d.box(35, y + 145, 205, 75, ["E1", "Пользователь"], BLUE)
        d.line([(240, y + 30), (535, y + 30), (620, y + 95)], "Изменения каталога", (380, y + 20))
        d.line([(620, y + 110), (535, y + 65), (240, y + 65)], "Данные каталога", (380, y + 58))
        d.line([(240, y + 160), (535, y + 160), (620, y + 135)], inp, (380, y + 150))
        d.line([(620, y + 150), (535, y + 205), (240, y + 205)], out, (380, y + 198))
    else:
        d.box(35, y + 75, 205, 90, ["E1", "Пользователь"], BLUE)
        d.line([(240, y + 102), (620, y + 102)], inp, (430, y + 89))
        d.line([(620, y + 145), (240, y + 145)], out, (430, y + 164))
    d.box(620, y + 75, 270, 95, title)
# Data stores and named flows. Repeated D2 denotes the same logical store.
y = 65
d.box(1135, y + 80, 275, 85, ["D1", "Пользователи и роли"], GOLD)
d.line([(890, y + 95), (1135, y + 95)], "Запрос профиля", (1012, y + 84))
d.line([(1135, y + 145), (890, y + 145)], "Профиль и права", (1012, y + 164))
y = 330
d.box(1135, y + 80, 275, 85, ["D2", "Объекты, финансы, задачи"], GOLD)
d.line([(890, y + 95), (1135, y + 95)], "Изменения записей", (1012, y + 84))
d.line([(1135, y + 145), (890, y + 145)], "Записи учёта", (1012, y + 164))
for y, primary, write, read, secondary in [
    (595, ["D3", "Датчики и показания"], "Показания", "История", "Сроки задач"),
    (860, ["D4", "Каталог субсидий"], "Изменения каталога", "Записи каталога", "Категории объектов")]:
    d.box(1135, y + 12, 275, 80, primary, GOLD)
    d.box(1135, y + 150, 275, 80, ["D2 · повтор", secondary], GOLD)
    d.line([(890, y + 92), (980, y + 92), (980, y + 34), (1135, y + 34)], write, (1050, y + 23))
    d.line([(1135, y + 70), (1010, y + 70), (1010, y + 112), (890, y + 112)], read, (1070, y + 62))
    d.line([(1135, y + 190), (990, y + 190), (990, y + 148), (890, y + 148)],
           secondary, (1055, y + 180))
d.text(725, 1160, "Повтор E1 и D2 обозначает те же сущности и хранилища. Контекст доступа проверяется для каждого запроса.", size=15)
d.save("dfd-level1")

d = Drawing(1450, 870, "D2 · Декомпозиция процесса 2 «Учёт»")
for y, title, store, inp, out in [
    (65, ["2.1", "Учитывать объекты"], ["D2.1", "Объекты"], "Записи объектов", "Список объектов"),
    (325, ["2.2", "Учитывать операции"], ["D2.2", "Финансы"], "Операции / запрос", "Операции / баланс"),
    (585, ["2.3", "Учитывать задачи"], ["D2.3", "Задачи"], "Задачи / запрос", "Задачи / статусы")]:
    d.box(35, y + 65, 220, 95, ["E1", "Пользователь"], BLUE)
    d.box(620, y + 65, 290, 95, title)
    d.box(1150, y + 65, 260, 95, store, GOLD)
    d.line([(255, y + 95), (620, y + 95)], inp, (435, y + 80))
    d.line([(620, y + 140), (255, y + 140)], out, (435, y + 160))
    d.line([(910, y + 95), (1150, y + 95)], "Изменения", (1030, y + 80))
    d.line([(1150, y + 140), (910, y + 140)], "Данные", (1030, y + 160))
d.text(725, 840, "D2.1–D2.3 — группы таблиц хранилища D2; E1 повторён для читаемости.")
d.save("dfd-level2")

d = Drawing(1800, 850, "B1 · BPMN 2.0 · Регистрация показания")
d.rect(24, 60, 1750, 235, "#f5f8f2", radius=0)
d.rect(24, 295, 1750, 520, "#f2f6fa", radius=0)
d.text(42, 87, "Дорожка · Пользователь", anchor="start", weight="bold")
d.text(42, 322, "Дорожка · Система", anchor="start", weight="bold")
d.circle(90, 175, 18, "")
d.box(140, 135, 220, 80, ["Ввести показание"], BLUE)
d.box(500, 135, 220, 80, ["Исправить показание"], BLUE)
d.line([(108, 175), (140, 175)])
d.line([(500, 175), (360, 175)])
d.box(400, 380, 220, 80, ["Проверить данные", "и доступ"])
d.line([(250, 215), (250, 420), (400, 420)])
d.diamond(730, 420, 44, "Доступ?")
d.line([(620, 420), (686, 420)])
d.diamond(970, 420, 44, "Верно?")
d.line([(774, 420), (926, 420)], "Да", (850, 405))
d.box(1080, 380, 210, 80, ["Сохранить показание"])
d.line([(1014, 420), (1080, 420)], "Да", (1047, 405))
d.line([(970, 376), (970, 260), (610, 260), (610, 215)], "Нет · ошибка данных", (790, 249))
d.box(650, 580, 235, 85, ["Сообщить об отказе"], GOLD)
d.line([(730, 464), (730, 580)], "Нет · нет доступа", (820, 530))
d.circle(960, 623, 20, "", end=True)
d.line([(885, 623), (940, 623)])
d.diamond(1390, 420, 45, "Норма?")
d.line([(1290, 420), (1345, 420)])
d.box(1500, 335, 225, 75, ["Показать норму"])
d.box(1500, 525, 225, 75, ["Показать уведомление"], GOLD)
d.line([(1390, 375), (1390, 372), (1500, 372)], "Да", (1450, 357))
d.line([(1390, 465), (1390, 562), (1500, 562)], "Нет", (1445, 548))
d.circle(1760, 420, 18, "", end=True)
d.line([(1725, 372), (1760, 372), (1760, 402)])
d.line([(1725, 562), (1760, 562), (1760, 438)])
d.text(45, 755, "Завершение · результат или отказ доступны пользователю. Физическое измерение выполняется вне системы.", size=15, anchor="start")
d.save("bpmn")

d = Drawing(1240, 1060, "ER1 · Логическая модель данных")
def entity(x, y, w, title, attrs):
    h = 45 + len(attrs) * 24
    d.rect(x, y, w, h, WHITE)
    d.rect(x, y, w, 38, PALE)
    d.text(x + 12, y + 25, title, anchor="start", weight="bold")
    d.text(x + 12, y + 60, attrs, size=14, anchor="start")
    return h
entity(30, 90, 275, "User · Django", ["PK id", "username"])
entity(385, 90, 300, "Farm", ["PK id", "FK owner_id (unique)", "name"])
entity(805, 90, 390, "Membership", ["PK id", "FK farm_id", "FK user_id (unique)", "role"])
entity(35, 350, 350, "Asset", ["PK id", "FK farm_id", "category, name, location", "quantity, unit, date?, notes"])
entity(450, 350, 345, "FinanceEntry", ["PK id", "FK farm_id", "name, kind, amount", "date, notes"])
entity(855, 350, 345, "Task", ["PK id", "FK farm_id", "name, due_date, status", "notes"])
entity(35, 650, 350, "Sensor", ["PK id", "FK asset_id", "name, unit, minimum, maximum"])
entity(450, 650, 345, "Reading", ["PK id", "FK sensor_id", "value, created"])
entity(855, 650, 345, "Subsidy", ["PK id", "category, name", "description, source?, deadline?"])
d.line([(165, 90), (165, 60), (1000, 60), (1000, 90)], "User → Membership · 1 : 0..1", (800, 54), arrow=False)
d.line([(305, 145), (385, 145)], "1 : 0..1", (345, 130), arrow=False)
d.line([(685, 165), (805, 165)], "1 : N", (745, 150), arrow=False)
d.line([(535, 207), (535, 295), (210, 295), (210, 350)], "1 : N", (300, 285), arrow=False)
d.line([(550, 207), (550, 350)], "1 : N", (590, 320), arrow=False)
d.line([(570, 207), (570, 260), (1025, 260), (1025, 350)], "1 : N", (950, 250), arrow=False)
d.line([(210, 491), (210, 650)], "1 : N", (248, 575), arrow=False)
d.line([(385, 740), (450, 740)], "1 : N", (417, 725), arrow=False)
d.text(855, 875, ["Subsidy — общий каталог.", "Категория сопоставляется с Asset.category.", "Внешний ключ отсутствует."], size=15)
d.text(30, 995, "PK — первичный ключ; FK — внешний ключ; ? — необязательное значение. Связь User с Membership: 1 : 0..1.", size=15, anchor="start")
d.save("er")
