import time
import hashlib
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class TTLCache:
    """
    Кеш с TTL (time-to-live) на базе словаря в памяти.

    Особенности:
    - Хранит данные в оперативной памяти (быстрый доступ)
    - Автоматически удаляет устаревшие записи по TTL
    - Логирует cache hit/miss для наблюдаемости

    В продакшене здесь должен быть Redis, но для учебного примера
    словарь в памяти полностью закрывает требования ТЗ.
    """

    def __init__(self, ttl_seconds: int = 600):
        """
        :param ttl_seconds: Время жизни записи в кеше (по умолчанию 10 минут = 600 сек)
        """
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, Dict[str, Any]] = {}

    def _build_key(
        self, message: str, temperature: float, system_prompt: str, model: str
    ) -> str:
        """
        Формирует уникальный ключ кеша из параметров запроса.

        Ключ должен учитывать все параметры, которые влияют на ответ LLM:
        - текст запроса
        - температура генерации
        - системный промпт
        - модель

        Используем MD5-хеш, чтобы ключ был компактным и уникальным.
        """
        raw_key = f"{message}:{temperature}:{system_prompt}:{model}"
        return hashlib.md5(raw_key.encode("utf-8")).hexdigest()

    def get(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """
        Пытается получить запись из кеша.

        :param cache_key: Уникальный ключ
        :return: Копия записи из кеша или None, если нет/устарела
        """
        if cache_key not in self._cache:
            logger.info(f"Cache MISS: key={cache_key[:8]}...")
            return None

        entry = self._cache[cache_key]
        current_time = time.time()

        # Проверяем, не истек ли TTL
        if current_time - entry["timestamp"] > self.ttl_seconds:
            # Запись устарела — удаляем
            del self._cache[cache_key]
            logger.info(f"Cache EXPIRED: key={cache_key[:8]}...")
            return None

        # Возвращаем КОПИЮ, чтобы не мутировать объект в кеше
        logger.info(f"Cache HIT: key={cache_key[:8]}...")
        return entry["data"].copy()

    def set(self, cache_key: str, data: Dict[str, Any]) -> None:
        """
        Сохраняет запись в кеш с текущим временем.

        :param cache_key: Уникальный ключ
        :param data: Данные для сохранения
        """
        self._cache[cache_key] = {"data": data, "timestamp": time.time()}
        logger.info(f"Cache SET: key={cache_key[:8]}..., ttl={self.ttl_seconds}s")

    def clear(self) -> None:
        """Очищает весь кеш (полезно для тестирования)."""
        self._cache.clear()
        logger.info("Cache cleared")

    def size(self) -> int:
        """Возвращает количество записей в кеше."""
        return len(self._cache)
