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

# Получаем папку с логами
BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"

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
