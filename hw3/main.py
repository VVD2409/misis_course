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

# Получаем папку с логами
BASE_DIR = Path(__file__).resolve().parent # Получаем путь к текущему файлу и берем его родительскую директорию
LOGS_DIR = BASE_DIR / "logs" # Получаем путь к папке logs внутри текущей директории

# Создаем список допустимых уровней логов
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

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

    # Наивное время получает пояс сервера и может находиться во втором проходе fold.
    if timestamp.tzinfo is None:
        zone = ZoneInfo(SERVER_TIMEZONES[server])
        timestamp = timestamp.replace(tzinfo=zone, fold=fold)

    return timestamp.astimezone(UTC)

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

    # Преобразуем строку времени в объект datetime
    timestamp = datetime.fromisoformat(time_str)

    return timestamp, level, message