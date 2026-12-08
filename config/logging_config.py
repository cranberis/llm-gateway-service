import logging
import json
import sys
from datetime import datetime, timezone
from typing import Any, Dict


class JSONFormatter(logging.Formatter):
    """
    Форматтер логов в JSON-формате.

    Преобразует стандартные записи логов в структурированный JSON,
    который можно парсить автоматически (ELK, Grafana, Splunk).

    В продакшене обычно используют библиотеку python-json-logger,
    но для учебного примера свой форматтер показывает понимание принципов.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Форматирует запись лога в JSON.

        :param record: Стандартная запись лога Python
        :return: JSON-строка
        """
        log_entry: Dict[str, Any] = {
            # ИСПРАВЛЕНО: используем datetime.now(timezone.utc) вместо utcnow()
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Добавляем имя функции, если есть
        if record.funcName:
            log_entry["function"] = record.funcName

        # Добавляем номер строки, если есть
        if record.lineno:
            log_entry["line"] = record.lineno

        # Если в логе есть дополнительные поля (extra={...}) — добавляем их
        for key, value in record.__dict__.items():
            if key not in (
                "name",
                "msg",
                "args",
                "created",
                "filename",
                "funcName",
                "levelname",
                "levelno",
                "lineno",
                "module",
                "msecs",
                "message",
                "pathname",
                "process",
                "processName",
                "relativeCreated",
                "stack_info",
                "exc_info",
                "exc_text",
                "thread",
                "threadName",
                "taskName",
            ):
                log_entry[key] = value

        # Если есть traceback (исключение) — добавляем
        if record.exc_info and record.exc_info[0] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging(level: str = "INFO") -> None:
    """
    Настраивает глобальное логирование приложения.

    :param level: Уровень логирования (DEBUG, INFO, WARNING, ERROR)
    """
    # Создаём корневой логгер
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Очищаем старые хендлеры (чтобы не дублировать при reload)
    root_logger.handlers.clear()

    # Создаём хендлер для вывода в консоль (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Применяем JSON-форматтер
    console_handler.setFormatter(JSONFormatter())

    # Добавляем хендлер к корневому логгеру
    root_logger.addHandler(console_handler)
