# === ВАРИАНТ ===
# ДЗ3 · вариант для: VVD2409
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "cache": "Europe/Lisbon",
    "payments": "UTC",
    "worker": "Europe/Prague",
}
# === КОНЕЦ ВАРИАНТА ===

# Импортируем необходимые модули
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import TypedDict
import re
import json

# Получаем папку с логами
BASE_DIR = Path(__file__).resolve().parent # Получаем путь к текущему файлу и берем его родительскую директорию
LOGS_DIR = BASE_DIR / "logs" # Получаем путь к папке logs внутри текущей директории

# Создаем список допустимых уровней логов
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


class LogRecord(TypedDict):
    timestamp: datetime
    timestamp_msk: datetime
    level: str
    message: str
    file: str
    line_no: int


# Создаем функцию для чтения логов из файлов
def read_logs(path: Path) -> list[str]:
    data = path.read_bytes() # Читаем данные из файла в байтах

    # Пробуем декодировать данные в строку и разбить на строки
    for encoding in ("utf-8-sig", "utf-8", "cp1251"):
        try:
            return data.decode(encoding).splitlines() # Пробуем декодировать данные в строку и разбить на строки
        except UnicodeDecodeError:
            continue # Если не получилось, пробуем следующий вариант

    # Если не получилось прочитать файл в указанных кодировках, выбрасываем исключение
    raise ValueError(f"Не удалось прочитать файл {path} в кодировках: utf-8-sig, utf-8, cp1251") 

# Создаем две переменные для хранения часовых поясов UTC и Москвы
UTC = ZoneInfo("UTC")
MSK = ZoneInfo("Europe/Moscow")

# Создаем функцию для нормализации времени в UTC
def to_utc(timestamp: datetime, server: str, fold: int = 0) -> datetime:

    # Наивное время получает пояс сервера и может находиться во втором проходе fold
    if timestamp.tzinfo is None:
        zone = ZoneInfo(SERVER_TIMEZONES[server])
        timestamp = timestamp.replace(tzinfo=zone, fold=fold)

    return timestamp.astimezone(UTC)

# Создаем функцию для нахождения самого длинного промежутока между двумя соседними по времени разобранными строками из всех файлов вместе, любого уровня
def find_longest_gap(records: list[LogRecord]) -> tuple[LogRecord, LogRecord, int]:
    # Сортируем записи по UTC, чтобы сравнивать соседние события во всех логах.
    ordered = sorted(records, key=lambda record: record["timestamp"])

    # Для промежутка нужны как минимум две записи
    if len(ordered) < 2:
        raise ValueError("Для поиска промежутка нужны хотя бы две записи")

    # Берём первый промежуток как начальный рекорд
    best_start = ordered[0]
    best_end = ordered[1]
    best_seconds = int(
        (best_end["timestamp"] - best_start["timestamp"]).total_seconds()
    )

    # Проверяем остальные пары соседних записей
    for i in range(1, len(ordered) - 1):
        start = ordered[i]
        end = ordered[i + 1]
        seconds = int((end["timestamp"] - start["timestamp"]).total_seconds())

        # Обновляем рекорд только при большем промежутке
        # При равенстве сохраняется первый, то есть самый ранний промежуток
        if seconds > best_seconds:
            best_start = start
            best_end = end
            best_seconds = seconds

    return best_start, best_end, best_seconds

# Создаем функцию для разбора одной строки лога
def parse_log_line(line: str) -> tuple[datetime, str, str]:
    text = line.strip()

    # Проверяем, что строка не пустая
    if not text:
        raise ValueError("Пустая строка лога")

    # Разбиваем строку на части по " | ", максимальная длина 2
    parts = text.split(" | ", maxsplit=2)

    # Проверяем, что длина списка parts не равна трем
    if len(parts) != 3:
        raise ValueError(f"Неверный формат строки лога: {line}")

    # Извлекаем время, уровень и сообщение
    time_str, level, message = parts

    # Проверяем, что уровень логирования допустимый
    if level not in LOG_LEVELS:
        raise ValueError(f"Недопустимый уровень логирования: {level}")

    # Проверяем не пустое сообщение
    if not message.strip():
        raise ValueError(f"Пустое сообщение в строке лога: {line}")

    # Преобразуем строку времени в объект datetime
    timestamp = datetime.fromisoformat(time_str)

    return timestamp, level, message

# Создаем списки для хранения корректных записей и некорректных строк
records: list[LogRecord] = []
bad_lines = []

# Создаем цикл для обработки всех файлов логов в папке LOGS_DIR
for log_file in sorted(LOGS_DIR.glob("*.log")):

    # Создаем переменные для хранения предыдущего времени
    previous_utc = None

    # Создаем цикл для обработки каждой строки в файле лога
    for line_no, line in enumerate(read_logs(log_file), start=1):
        if not line.strip():
            continue

        # Пробуем разобрать строку лога и добавить ее в список records
        try:
            timestamp, level, message = parse_log_line(line)

            # Если время не имеет часового пояса, то считаем его местным временем сервера и переводим в UTC
            if timestamp.tzinfo is None:

                # Находим все возможные варианты времени в UTC для данного локального времени и сервера
                candidates = sorted({
                    # Преобразуем локальное время в UTC с fold=0 и fold=1
                    to_utc(timestamp, log_file.stem, fold=0), 
                    to_utc(timestamp, log_file.stem, fold=1)
                })

                # Находим первый вариант времени в UTC, который больше или равен предыдущему времени в UTC
                timestamp_utc = next((candidate for candidate in candidates if previous_utc is None or candidate >= previous_utc), None)

                # Если предыдущего времени в UTC нет, то выводим ошибку, что время в UTC не может быть определено для строки лога
                if timestamp_utc is None:
                    raise ValueError(f"Время в UTC не может быть определено для строки лога: {line}")

                # Сохраняем в timestamp первый вариант времени в UTC, который больше или равен предыдущему времени в UTC
                timestamp = timestamp_utc

            else:
                # Если время уже имеет часовой пояс, то переводим его в UTC
                timestamp = timestamp.astimezone(UTC)

            # Сохраняем текущее время в UTC как предыдущего времени в UTC для следующей строки лога
            previous_utc = timestamp

            records.append({
                "timestamp": timestamp,
                "timestamp_msk": timestamp.astimezone(MSK),
                "level": level,
                "message": message,
                "file": log_file.name,
                "line_no": line_no,
            })

        # Если произошла ошибка при разборе строки лога, добавляем информацию о некорректной строке в список bad_lines
        except ValueError as error:

            print(f"Ошибка при разборе строки лога в файле {log_file.name}, строка {line_no}: {error}")

            bad_lines.append({
                "file": log_file.name,
                "line_no": line_no,
                "reason": str(error),
            })

# Создаем словарь для подсчета количества записей по уровням логирования
levels = {level: 0 for level in LOG_LEVELS}

# Создаем словарь для подсчета ERROR по часам Москвы
errors_by_hour_msk = {f"{hour:02d}": 0 for hour in range(24)}

# Создаем словарь для подсчета количества ошибок по шаблонам сообщений
error_counts = {}

# Подсчитываем все уровни и отдельно ошибки по часам Москвы
for record in records:

    level = record["level"]
    levels[level] += 1

    # Если уровень логирования равен ERROR, то увеличиваем счетчик ошибок по часам Москвы
    if level == "ERROR":
        hour = record["timestamp_msk"].strftime("%H")
        errors_by_hour_msk[hour] += 1

        error_message = re.sub(r"\d+", "<N>", record["message"])
        error_counts[error_message] = error_counts.get(error_message, 0) + 1

# Сортируем словарь error_counts сначала по убаванию количества ошибок, а затем по алфавиту сообщений
top_errors = [
    [error_message, count] 
    for error_message, count in sorted(
        error_counts.items(),
        key=lambda item: (-item[1], item[0])
    )[:5]
]

# Передаем времена всех корректных записей в UTC, независимо от уровня логирования
gap_start_record, gap_end_record, gap_seconds = find_longest_gap(records)

# Для отчёта переводим начало и конец разрыва в московское время
longest_gap = {
    "start": gap_start_record["timestamp_msk"].isoformat(),
    "end": gap_end_record["timestamp_msk"].isoformat(),
    # Длительность оставляем целым числом секунд
    "seconds": gap_seconds
}

# Сортируем нераспознанные строки по файлу и номеру строки
sorted_bad_lines = sorted(bad_lines, key=lambda item: (item["file"], item["line_no"]))

# Собираем все рассчитанные показатели в структуру будущего JSON-отчета
report = {
    "levels": levels,
    "errors_by_hour_msk": errors_by_hour_msk,
    "top_errors": top_errors,
    "longest_gap": longest_gap,
    "bad_lines": sorted_bad_lines
}

# Записываем отчет в JSON рядом со скриптом, сохраняя кириллицу и форматирование
with open(BASE_DIR / "report.json", "w", encoding="UTF-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

# Создаем текстовый отчет в TXT рядом со скриптом
separator = "=" * 64

# Начинаем отчет с заголовка и общей статистики.
report_lines = [
    separator,
    "СВОДНЫЙ ОТЧЕТ ПО ЛОГАМ".center(64),
    separator,
    "",
    f"Корректных записей: {sum(report["levels"].values())}",
    f"Нераспознанных строк: {len(report["bad_lines"])}",
    "",
    "1. Уровни логирования",
    "-"*64
]

# Выводим количество записей отдельно для каждого уровня.
for level, count in report["levels"].items():
    report_lines.append(f" {level:<10} {count:>6}")

# Показываем только часы, в которые были ошибки, чтобы сводка оставалась короткой.
report_lines.extend(["", "2. Ошибки по часам Москвы", "-"*64])

# Оставляем только часы с ненулевым числом ошибок.
hours_with_errors = [
    (hour, count)
    for hour, count in report["errors_by_hour_msk"].items()
    if count > 0
]

# Выводим найденные часы или сообщаем, что ошибок не было.
if hours_with_errors:
    for hour, count in hours_with_errors:
        report_lines.append(f" {hour}:00 - {count}")
else:
    report_lines.append("  Ошибок нет")

# Добавляем шаблоны пяти самых частых ошибок и число их повторений.
report_lines.extend(["", "3. Частые ошибки", "-"*64])

if report["top_errors"]:
    for number, (message, count) in enumerate(report["top_errors"], start=1):
        report_lines.append(f" {number}. {count} раз(а) - {message}")
else:
    report_lines.append(" Ошибок нет")

# Показываем начало, конец и длительность максимального промежутка тишины.
gap = report["longest_gap"]
report_lines.extend([
    "",
    "4. Самый длинный простой",
    "-"*64,
    "  Последняя запись перед простоем:",
    f"    Время: {gap['start']}",
    f"    Источник: {gap_start_record['file']}:{gap_start_record['line_no']}",
    f"    Уровень и сообщение: {gap_start_record['level']} | {gap_start_record['message']}",
    "  Первая запись после простоя:",
    f"    Время: {gap['end']}",
    f"    Источник: {gap_end_record['file']}:{gap_end_record['line_no']}",
    f"    Уровень и сообщение: {gap_end_record['level']} | {gap_end_record['message']}",
    f"  Длительность: {gap["seconds"]} сек.",
    "",
    "5. Нераспознанные строки",
    "-"*64
])

# Перечисляем битые строки или явно сообщаем, что их нет.
if report["bad_lines"]:
    for item in report["bad_lines"]:
        report_lines.append(f"  {item["file"]}:{item["line_no"]} - {item["reason"]}")
else:
    report_lines.append("   Битых строк нет")

report_lines.extend(["", separator])

# Соединяем строки переносами и сохраняем файл в UTF-8 рядом со скриптом.
report_txt_path = BASE_DIR / "report.txt"
report_txt_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")