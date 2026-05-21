from docx import Document
from docx.shared import Pt, Cm, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# =========================
# ДАННЫЕ ДЛЯ ЗАПОЛНЕНИЯ
# =========================
UNIVERSITY = "НАЗВАНИЕ УЧЕБНОГО ЗАВЕДЕНИЯ"
FACULTY = "ФАКУЛЬТЕТ / ИНСТИТУТ"
DEPARTMENT = "КАФЕДРА"
DISCIPLINE = "Автоматизированное тестирование"
WORK_TYPE = "ОТЧЕТ ПО ПРАКТИЧЕСКОЙ РАБОТЕ"
TOPIC = "Тема 27. Автоматизированное кросс-браузерное тестирование редиректов и статус-кодов веб-приложения"

STUDENT_NAME = "ФИО СТУДЕНТА"
STUDENT_GROUP = "ГРУППА"
TEACHER_NAME = "ФИО ПРЕПОДАВАТЕЛЯ"
CITY = "Москва"
YEAR = "2026"

GITHUB_LINK = "https://github.com/your-repo"
ALLURE_LINK = "allure-report/index.html"
VIDEO_LINK = "https://disk.yandex.ru/your-video-link"

OUTPUT_FILE = "report_topic_27.docx"


# =========================
# СЛУЖЕБНЫЕ ФУНКЦИИ
# =========================
def set_font(run, size=14, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")

    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"

    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def configure_document(doc):
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(14)

    for section in doc.sections:
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(30)
        section.right_margin = Mm(15)

        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_number(p)


def format_paragraph(paragraph, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True):
    paragraph.alignment = align
    pf = paragraph.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25) if indent else Cm(0)


def add_paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, bold=False):
    p = doc.add_paragraph()
    format_paragraph(p, align=align, indent=indent)
    r = p.add_run(text)
    set_font(r, 14, bold)
    return p


def add_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(0)
    r = p.add_run(text)
    set_font(r, 14, True)
    return p


def add_subheading(doc, text):
    p = doc.add_paragraph()
    format_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False)
    r = p.add_run(text)
    set_font(r, 14, True)
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def make_title_page(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for line in [UNIVERSITY, FACULTY, DEPARTMENT]:
        r = p.add_run(line + "\n")
        set_font(r, 14, False)

    for _ in range(8):
        add_paragraph(doc, "", indent=False)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(WORK_TYPE + "\n")
    set_font(r, 14, True)
    r = p.add_run(f'по дисциплине «{DISCIPLINE}»\n')
    set_font(r, 14, False)
    r = p.add_run(f'на тему: «{TOPIC}»')
    set_font(r, 14, False)

    for _ in range(6):
        add_paragraph(doc, "", indent=False)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(0)

    for line in [
        f"Выполнил: студент группы {STUDENT_GROUP}",
        STUDENT_NAME,
        "",
        f"Проверил: {TEACHER_NAME}"
    ]:
        r = p.add_run(line + "\n")
        set_font(r, 14, False)

    for _ in range(7):
        add_paragraph(doc, "", indent=False)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{CITY} — {YEAR}")
    set_font(r, 14, False)


def remove_page_number_from_first_page(doc):
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    first_footer = section.first_page_footer
    p = first_footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table_with_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for border_name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), '000000')
        borders.append(border)
    tblPr.append(borders)


def format_table(table):
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf = p.paragraph_format
                pf.line_spacing = 1.0
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                pf.first_line_indent = Cm(0)
                for run in p.runs:
                    set_font(run, 12, False)


# =========================
# СОЗДАНИЕ ДОКУМЕНТА
# =========================
doc = Document()
configure_document(doc)
remove_page_number_from_first_page(doc)

# =========================
# 1. ТИТУЛЬНЫЙ ЛИСТ
# =========================
make_title_page(doc)
page_break(doc)

# =========================
# 2. ВВЕДЕНИЕ
# =========================
add_heading(doc, "2. Введение")
add_paragraph(doc,
    "Кросс-браузерное тестирование является важной частью обеспечения качества веб-приложений, "
    "поскольку одно и то же поведение системы может по-разному проявляться в различных браузерах "
    "и их версиях. Проверка редиректов, заголовков ответа и HTTP-статусов особенно важна для "
    "стабильной навигации, корректной маршрутизации пользователей, SEO-оптимизации и диагностики ошибок."
)
add_paragraph(doc,
    "Целью данной работы является разработка и выполнение автоматизированных тестов для проверки "
    "редиректов, цепочек перенаправлений, кодов ответов 3xx/4xx/5xx, а также заголовка Location "
    "в нескольких браузерах."
)
add_paragraph(doc,
    "Для достижения поставленной цели были решены следующие задачи: настроить окружение для "
    "автоматизации тестирования; реализовать структуру тестового проекта; обеспечить кросс-браузерный "
    "запуск сценариев; написать тесты для анализа редиректов и HTTP-ответов; выполнить прогоны "
    "и проанализировать результаты."
)
add_paragraph(doc,
    "Актуальность кросс-браузерного подхода обусловлена тем, что различия в браузерных движках, "
    "реализации сетевого стека, механизмах обработки ошибок и отображении страниц могут приводить "
    "к расхождению фактического поведения приложения. Автоматизация позволяет сделать такую проверку "
    "повторяемой, быстрой и более объективной."
)

# =========================
# 3. АРХИТЕКТУРА ПРОЕКТА
# =========================
add_heading(doc, "3. Описание архитектуры проекта")
add_paragraph(doc,
    "Архитектура тестового проекта построена на основе связки Python, Selenium WebDriver, pytest и requests. "
    "Для организации взаимодействия с браузером используется Selenium, а для прямого анализа HTTP-ответов — requests."
)
add_paragraph(doc,
    "В проекте применен упрощенный подход Page Object Model (POM). Базовый класс страницы содержит "
    "общие методы: открытие URL, получение текущего адреса страницы, получение заголовка вкладки "
    "и сохранение скриншотов. Это позволяет избежать дублирования кода и делает тесты более читаемыми."
)
add_paragraph(doc,
    "Фреймворк pytest используется для параметризации, организации fixture и выполнения набора тестов. "
    "Через файл conftest.py реализуется инициализация драйверов браузеров Google Chrome, Mozilla Firefox "
    "и Microsoft Edge."
)
add_paragraph(doc,
    "Для управления драйверами использовался webdriver-manager, а в случае необходимости — локально "
    "подключаемые бинарные файлы драйверов. Отчетность о прогоне тестов формировалась при помощи Allure."
)
add_paragraph(doc,
    "С точки зрения CI архитектура проекта допускает интеграцию в конвейер непрерывной интеграции. "
    "Тесты могут запускаться по команде pytest, а результаты — автоматически публиковаться в виде Allure-отчета. "
    "В рамках практической работы полноценный CI-конвейер не разворачивался, однако структура проекта "
    "совместима с GitHub Actions, GitLab CI или Jenkins."
)
add_subheading(doc, "Структура проекта:")
add_paragraph(doc, "pages/base_page.py — базовый класс для работы со страницами.", indent=False)
add_paragraph(doc, "tests/test_redirects.py — основной файл с тестовыми сценариями.", indent=False)
add_paragraph(doc, "conftest.py — инициализация браузеров и fixture pytest.", indent=False)
add_paragraph(doc, "pytest.ini — настройки запуска тестов и Allure.", indent=False)
add_paragraph(doc, "requirements.txt — список зависимостей проекта.", indent=False)
add_paragraph(doc, "screenshots/ — каталог для сохранения скриншотов.", indent=False)
add_paragraph(doc, "allure-results/ — каталог с результатами для Allure.", indent=False)

# =========================
# 4. МАТРИЦА ПОКРЫТИЯ И МЕТОДИКА
# =========================
add_heading(doc, "4. Матрица кросс-браузерного покрытия и методика тестирования")
add_paragraph(doc,
    "Тестирование выполнялось в трех браузерах: Google Chrome, Mozilla Firefox и Microsoft Edge. "
    "Для каждого сценария проверялись как сетевые характеристики ответа, так и фактическое поведение "
    "страницы в браузере."
)

table = doc.add_table(rows=1, cols=5)
add_table_with_borders(table)
hdr = table.rows[0].cells
hdr[0].text = "№"
hdr[1].text = "Тестовый сценарий"
hdr[2].text = "Chrome"
hdr[3].text = "Firefox"
hdr[4].text = "Edge"

rows = [
    ["1", "Проверка редиректа /redirect/1", "Да", "Да", "Да"],
    ["2", "Проверка статуса 404", "Да", "Да", "Да"],
    ["3", "Проверка статуса 500", "Да", "Да", "Да"],
    ["4", "Проверка цепочки редиректов /redirect/3", "Да", "Да", "Да"],
    ["5", "Проверка заголовка Location", "Да", "Да", "Да"],
]

for row_data in rows:
    row = table.add_row().cells
    for i, value in enumerate(row_data):
        row[i].text = value

format_table(table)

add_paragraph(doc,
    "Методика тестирования включала два уровня проверки. На первом уровне через библиотеку requests "
    "производилась проверка статус-кодов, заголовков ответа и истории перенаправлений. На втором уровне "
    "через Selenium выполнялась проверка фактического поведения браузера: открытие URL, переход на конечную "
    "страницу и сопоставление текущего адреса страницы с ожидаемым."
)
add_paragraph(doc,
    "Для параметризованных тестов были заданы разные наборы входных URL. Это позволило покрыть редиректы, "
    "клиентские ошибки и серверные ошибки в рамках одного тестового набора."
)

# =========================
# 5. РЕЗУЛЬТАТЫ
# =========================
add_heading(doc, "5. Результаты выполнения")
add_paragraph(doc,
    "По итогам выполнения тестового набора было получено 15 успешных результатов из 15 возможных. "
    "Тесты были выполнены во всех трех браузерах, предусмотренных матрицей покрытия."
)

table2 = doc.add_table(rows=1, cols=4)
add_table_with_borders(table2)
hdr = table2.rows[0].cells
hdr[0].text = "Показатель"
hdr[1].text = "Значение"
hdr[2].text = "Комментарий"
hdr[3].text = "Статус"

result_rows = [
    ["Количество сценариев", "5", "Реализованы и выполнены", "OK"],
    ["Количество браузеров", "3", "Chrome, Firefox, Edge", "OK"],
    ["Общее число запусков", "15", "5 сценариев × 3 браузера", "OK"],
    ["Pass", "15", "Все тесты завершены успешно", "OK"],
    ["Fail", "0", "Критические падения отсутствуют", "OK"],
]

for row_data in result_rows:
    row = table2.add_row().cells
    for i, value in enumerate(row_data):
        row[i].text = value

format_table(table2)

add_paragraph(doc,
    "Статистика Pass/Fail показала полное прохождение набора тестов. Это свидетельствует о том, "
    "что на момент итогового прогона тестовые сценарии работали стабильно, а логика проверки редиректов "
    "и статус-кодов была реализована корректно."
)
add_paragraph(doc,
    "Графическое представление результатов может быть дополнительно сформировано в виде диаграммы "
    "распределения Pass/Fail в Microsoft Word или приложено из Allure Report. В текущем отчете численные "
    "результаты представлены в табличной форме."
)
add_paragraph(doc,
    "Скриншоты отклонений и нестандартных ситуаций сохранялись в ходе отладки тестов. "
    "Итоговый успешный прогон также сопровождался сохранением скриншотов по каждому сценарию."
)

# =========================
# 6. АНАЛИЗ ДЕФЕКТОВ
# =========================
add_heading(doc, "6. Анализ 3–5 ключевых дефектов")
add_paragraph(doc,
    "В процессе разработки и отладки автотестов были выявлены и проанализированы ключевые проблемы, "
    "связанные преимущественно с окружением и внешней инфраструктурой."
)

table3 = doc.add_table(rows=1, cols=6)
add_table_with_borders(table3)
hdr = table3.rows[0].cells
hdr[0].text = "№"
hdr[1].text = "Дефект / проблема"
hdr[2].text = "Окружение и шаги"
hdr[3].text = "Логи / проявление"
hdr[4].text = "Severity"
hdr[5].text = "Priority"

defect_rows = [
    [
        "1",
        "Не найден Chrome binary",
        "Windows, запуск тестов в Chrome без установленного браузера",
        "SessionNotCreatedException: cannot find Chrome binary",
        "High",
        "High"
    ],
    [
        "2",
        "Не найден Firefox binary",
        "Windows, запуск тестов в Firefox без доступного браузера",
        "Expected browser binary location, but unable to find binary",
        "High",
        "High"
    ],
    [
        "3",
        "Превышение лимита GitHub API при загрузке geckodriver",
        "Первый запуск Firefox через webdriver-manager",
        "API rate limit exceeded",
        "Medium",
        "Medium"
    ],
    [
        "4",
        "Нестабильный ответ httpbin.org",
        "Выполнение сценариев /status/500 и redirect-to",
        "Вместо ожидаемого кода 500 или 302 сервис периодически возвращал 502",
        "Medium",
        "Medium"
    ],
    [
        "5",
        "Некорректное отображение отдельных скриншотов в Firefox",
        "Сохранение снимка после перехода или редиректа",
        "Белый экран на части изображений при сохранении скриншота",
        "Low",
        "Low"
    ],
]

for row_data in defect_rows:
    row = table3.add_row().cells
    for i, value in enumerate(row_data):
        row[i].text = value

format_table(table3)

add_paragraph(doc,
    "Анализ показал, что большинство выявленных проблем не относятся к логике самих тестов, "
    "а связаны с конфигурацией окружения, загрузкой драйверов и нестабильностью внешнего тестового стенда."
)

# =========================
# 7. ВЫВОДЫ И РЕКОМЕНДАЦИИ
# =========================
add_heading(doc, "7. Выводы и рекомендации разработчикам")
add_paragraph(doc,
    "По результатам выполнения практической работы можно сформулировать ряд рекомендаций."
)
add_paragraph(doc,
    "Во-первых, при реализации редиректов необходимо обеспечивать корректную настройку заголовка Location "
    "и минимизировать длину цепочки перенаправлений."
)
add_paragraph(doc,
    "Во-вторых, необходимо предусматривать единообразную обработку клиентских и серверных ошибок, "
    "чтобы разные браузеры получали предсказуемое поведение и корректные сообщения об ошибках."
)
add_paragraph(doc,
    "В-третьих, для стабильного автоматизированного тестирования рекомендуется использовать контролируемый "
    "тестовый стенд или mock-сервис вместо полностью внешнего публичного ресурса."
)
add_paragraph(doc,
    "В-четвертых, драйверы браузеров и сами браузеры должны быть согласованы по версиям, а в CI-пайплайне "
    "необходимо явно фиксировать зависимости и предусматривать кэширование артефактов."
)
add_paragraph(doc,
    "С точки зрения приоритетов наибольшее внимание следует уделить стабильности окружения, "
    "предсказуемости ответов сервера и повторяемости результатов тестирования."
)

# =========================
# 8. ЗАКЛЮЧЕНИЕ
# =========================
add_heading(doc, "8. Заключение")
add_paragraph(doc,
    "В ходе выполнения практической работы были освоены базовые и прикладные навыки автоматизированного "
    "кросс-браузерного тестирования веб-приложений. Были изучены средства Selenium WebDriver, pytest, "
    "requests и Allure, а также подходы к организации тестового проекта."
)
add_paragraph(doc,
    "В процессе работы были отработаны компетенции по настройке окружения, написанию автотестов, "
    "анализу HTTP-ответов, обработке редиректов и интерпретации результатов выполнения."
)
add_paragraph(doc,
    "Основные сложности были связаны с особенностями драйверов браузеров, ограничениями внешней инфраструктуры "
    "и нестабильностью стороннего тестового ресурса. Путями улучшения являются использование более стабильного "
    "локального тестового стенда, интеграция проекта в CI и дальнейшее расширение покрытия тестовыми сценариями."
)

# =========================
# 9. ИСТОЧНИКИ
# =========================
add_heading(doc, "9. Список использованных источников")
sources = [
    "1. ГОСТ 7.32-2017. Отчет о научно-исследовательской работе. Структура и правила оформления.",
    "2. Selenium documentation : официальный сайт. URL: https://www.selenium.dev/ (дата обращения: 21.05.2026).",
    "3. pytest documentation : официальный сайт. URL: https://docs.pytest.org/ (дата обращения: 21.05.2026).",
    "4. Requests documentation : официальный сайт. URL: https://requests.readthedocs.io/ (дата обращения: 21.05.2026).",
    "5. Allure Report documentation : официальный сайт. URL: https://allurereport.org/ (дата обращения: 21.05.2026).",
    "6. MDN Web Docs. HTTP response status codes. URL: https://developer.mozilla.org/ (дата обращения: 21.05.2026).",
    "7. webdriver-manager documentation. URL: https://pypi.org/project/webdriver-manager/ (дата обращения: 21.05.2026)."
]
for src in sources:
    add_paragraph(doc, src)

# =========================
# 10. ПРИЛОЖЕНИЯ
# =========================
add_heading(doc, "10. Приложения")
add_subheading(doc, "Приложение А. Ссылка на GitHub")
add_paragraph(doc, GITHUB_LINK, indent=False)

add_subheading(doc, "Приложение Б. Ссылка на Allure-отчет")
add_paragraph(doc, ALLURE_LINK, indent=False)

add_subheading(doc, "Приложение В. Полные логи выполнения")
add_paragraph(doc,
    "В качестве приложения прикладываются консольные логи выполнения pytest, "
    "ошибки настройки драйверов, а также сообщения об особенностях внешнего ресурса httpbin.org.",
    indent=False
)

add_subheading(doc, "Приложение Г. Видео-демонстрация")
add_paragraph(doc, VIDEO_LINK, indent=False)

# Сохраняем
doc.save(OUTPUT_FILE)
print(f"Документ успешно создан: {OUTPUT_FILE}")