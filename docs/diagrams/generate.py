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

d = Drawing(1100, 610, "A−0 · Контекст IDEF0")
d.box(360, 235, 380, 135, ["A0", "Вести учёт хозяйства"])
d.line([(550, 130), (550, 235)], "Роли, правила учёта, пороги", (550, 110))
d.line([(55, 285), (360, 285)], ["Записи объектов,", "операции, показания"], (190, 245))
d.line([(740, 285), (1040, 285)], ["Списки, баланс,", "уведомления"], (900, 245))
d.line([(550, 475), (550, 370)], ["Владелец, управляющий,", "Django, БД"], (550, 505))
d.save("idef0-context")

d = Drawing(1100, 660, "A0 · Декомпозиция функций")
for x, label in [(95, ["A1", "Проверять доступ"]), (410, ["A2", "Вести учёт"]), (725, ["A3", "Оценивать состояние"])]:
    d.box(x, 245, 255, 115, label)
    d.line([(x + 127, 150), (x + 127, 245)], "Правила доступа" if x == 95 else "Правила и пороги", (x + 127, 135))
    d.line([(x + 127, 465), (x + 127, 360)], "Пользователь / БД" if x == 95 else "Django / БД", (x + 127, 490))
d.line([(25, 300), (95, 300)], "Запрос", (54, 280))
d.line([(350, 300), (410, 300)], "Роль", (380, 280))
d.line([(665, 300), (725, 300)], "Данные", (695, 280))
d.line([(980, 300), (1070, 300)], "Результат", (1025, 280))
d.text(550, 590, "A2 раскрывается на дочерней диаграмме A2.", size=15)
d.save("idef0-a0")

d = Drawing(1100, 650, "A2 · Ведение учёта")
for y, label, inp, out in [
    (115, ["A21", "Учитывать объекты"], "Данные объектов", "Реестр объектов"),
    (280, ["A22", "Учитывать финансы"], "Операции", "Баланс"),
    (445, ["A23", "Учитывать задачи"], "Сроки и задачи", "Статусы")]:
    d.box(390, y, 320, 95, label)
    d.line([(60, y + 48), (390, y + 48)], inp, (220, y + 32))
    d.line([(710, y + 48), (1040, y + 48)], out, (880, y + 32))
    d.line([(550, y + 2 - 35), (550, y)], "Правила", (620, y - 12))
    d.line([(550, y + 130), (550, y + 95)], "БД / Django", (640, y + 122))
d.save("idef0-a2")

d = Drawing(1100, 560, "D0 · Контекст DFD")
d.box(35, 180, 230, 105, ["E1", "Пользователь"], BLUE)
d.box(410, 175, 280, 120, ["P0", "Моё хозяйство"])
d.box(840, 180, 220, 105, ["E2", "Администратор"], BLUE)
d.line([(265, 205), (410, 205)], ["Учётные данные,", "записи, показания"], (335, 145))
d.line([(410, 265), (265, 265)], ["Списки, баланс,", "уведомления"], (335, 330))
d.line([(840, 205), (690, 205)], "Каталог субсидий", (765, 145))
d.line([(690, 265), (840, 265)], "Данные каталога", (765, 330))
d.text(550, 445, "Стрелки обозначают данные, пересекающие границу системы.")
d.save("dfd-context")

d = Drawing(1200, 850, "D1 · Потоки данных системы")
d.box(30, 95, 190, 70, ["E1", "Пользователь"], BLUE)
d.box(980, 95, 190, 70, ["E2", "Администратор"], BLUE)
for x, name in [(45, ["1", "Доступ"]), (335, ["2", "Учёт"]),
                (625, ["3", "Мониторинг"]), (915, ["4", "Каталог"])]:
    d.box(x, 350, 235, 90, name)
for x, name, request, result in [
    (45, ["D1", "Пользователи, роли"], "Проверка учётных данных", "Профиль и права"),
    (335, ["D2", "Объекты, финансы,", "задачи"], "Изменения записей", "Списки и баланс"),
    (625, ["D3", "Датчики, показания"], "Показания", "История измерений"),
    (915, ["D4", "Субсидии"], "Записи каталога", "Подборка субсидий")]:
    d.box(x, 630, 235, 95, name, GOLD)
    d.line([(x + 80, 440), (x + 80, 630)], request, (x + 80, 505))
    d.line([(x + 155, 630), (x + 155, 440)], result, (x + 155, 575))
for x, label, y in [(160, "Учётные данные", 210), (450, "Записи", 235),
                    (740, "Показания", 260), (1040, "Запрос каталога", 285)]:
    d.line([(125, 165), (125, y), (x, y), (x, 350)], label, (x - 30, y - 10))
d.line([(1075, 165), (1075, 350)], "Каталог", (1120, 325))
d.line([(1160, 395), (1185, 395), (1185, 775), (15, 775), (15, 145), (30, 145)],
       "Ответы пользователю · сессия, списки, уведомления, каталог", (600, 800))
d.text(600, 830, "Результаты мониторинга вычисляются из показаний и сроков задач.", size=14)
d.save("dfd-level1")

d = Drawing(1100, 700, "D2 · Декомпозиция процесса 2 «Учёт»")
d.box(25, 255, 180, 85, ["E1", "Пользователь"], BLUE)
for y, label, store, flow in [
    (90, ["2.1", "Учитывать объекты"], ["D2.1", "Объекты"], "Объекты"),
    (270, ["2.2", "Учитывать операции"], ["D2.2", "Финансы"], "Операции"),
    (450, ["2.3", "Учитывать задачи"], ["D2.3", "Задачи"], "Задачи")]:
    d.box(390, y, 300, 85, label)
    d.box(875, y, 190, 85, store, GOLD)
    d.line([(205, 295), (295, 295), (295, y + 30), (390, y + 30)], flow, (335, y + 18))
    d.line([(690, y + 25), (875, y + 25)], "Запись", (780, y + 14))
    d.line([(875, y + 60), (690, y + 60)], "Данные", (780, y + 79))
    d.line([(390, y + 70), (350, y + 70), (350, 320), (205, 320)], arrow=True)
d.text(540, 620, "Ответы E1 содержат списки объектов, баланс и статусы задач.")
d.save("dfd-level2")

d = Drawing(1250, 720, "B1 · Ввод показания датчика · BPMN 2.0")
d.rect(24, 60, 1200, 235, "#f5f8f2", radius=0)
d.rect(24, 295, 1200, 390, "#f2f6fa", radius=0)
d.text(40, 85, "Пользователь", anchor="start", weight="bold")
d.text(40, 320, "Система", anchor="start", weight="bold")
d.circle(90, 180, 18, "")
d.box(135, 145, 175, 70, ["Ввести", "показание"], BLUE)
d.line([(108, 180), (135, 180)])
d.box(355, 355, 175, 75, ["Проверить", "данные и доступ"])
d.line([(222, 215), (222, 390), (355, 390)])
d.diamond(600, 392, 40, "Верно?")
d.line([(530, 392), (560, 392)])
d.line([(600, 352), (600, 245), (222, 245), (222, 215)], "Нет · исправить", (430, 235))
d.box(670, 355, 170, 75, ["Сохранить", "показание"])
d.line([(640, 392), (670, 392)], "Да", (655, 375))
d.diamond(910, 392, 43, "Норма?")
d.line([(840, 392), (867, 392)])
d.box(990, 330, 185, 70, ["Показать", "норму"])
d.box(990, 465, 185, 70, ["Показать", "уведомление"], GOLD)
d.line([(910, 349), (910, 365), (990, 365)], "Да", (957, 350))
d.line([(910, 435), (910, 500), (990, 500)], "Нет", (950, 485))
d.circle(1195, 590, 19, "", end=True)
d.line([(1082, 400), (1082, 570), (1195, 570), (1195, 571)])
d.line([(1082, 535), (1082, 590), (1176, 590)])
d.text(45, 645, "Начало: пользователь готов ввести показание. Конец: результат доступен в мониторинге.", size=14, anchor="start")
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
