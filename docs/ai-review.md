# AI-рев'ю патча звітів

## Знахідка 1. Неіснуючий метод `csv.writer.write_row`

Що не так. `src/app/reports.py:31` викликає `writer.write_row(_as_row(item))`, хоча в стандартному модулі `csv` цей метод називається `writerow` (як у рядку 28).

Чим загрожує. На порожньому списку записів цикл не виконується і тести мовчать, але при першому ж створеному записі `GET /reports/export.csv` падає на живому сервісі з `AttributeError` (HTTP 500).

Як перевірено. Після `POST /items` запит `GET /reports/export.csv` падав з кодом `500`; після виправлення на `writerow` і додавання `test_export_csv_returns_created_items` тест перевіряє реальний CSV-вивід.

## Знахідка 2. Path Traversal через параметр `filename`

Що не так. `src/app/reports.py:65` підставляє параметр запиту `filename` без валідації напряму в `os.path.join(EXPORT_DIR, filename)`.

Чим загрожує. Запит виду `GET /reports/export.csv?filename=../escape.csv` дозволяє записати файл за межі теки `exports/` у робочому каталозі або перезаписати службові файли сервісу.

Як перевірено. Запит `GET /reports/export.csv?filename=../probe.csv` до виправлення повертав `200` і створював файл у батьківській теці; тест `test_export_csv_rejects_path_traversal` тепер вимагає `422` і відсутність файла поза `exports/`.

## Знахідка 3. Порожній тест експорту, завжди зелений

Що не так. `tests/test_reports.py:18` після `storage.clear()` не додає жодного запису й ітерується порожнім списком `for item in storage.list_all():` (0 ітерацій), не викликаючи `GET /reports/export.csv`.

Чим загрожує. Тест залишався зеленим навіть із неіснуючим методом `write_row` і з уразливістю Path Traversal, створюючи хибне відчуття безпеки в CI.

Як перевірено. Переписаний тест із реальним `POST /items` і `GET /reports/export.csv` падає на початковій версії патча (`tests/test_reports.py:19`).

## Знахідка 4. Надмірна фабрика форматтерів (YAGNI)

Що не так. `src/app/reports.py:35` оголошує `ReportFormatter(ABC)`, `CsvReportFormatter` і `ReportFormatterFactory` (рядки 35-52) заради одного виклику `build_csv(items)`.

Чим загрожує. Займає 18 зайвих рядків, ускладнює читання модуля та додає непотрібний шар абстракції, який уповільнює подальші правки.

Як перевірено. Переглядом `src/app/reports.py:35` і прибиранням фабрики з прямим викликом `build_csv(storage.list_all())` - усі тести та лінтер проходять.