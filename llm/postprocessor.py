import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ResponsePostProcessor:
    """
    Пост-обработка ответа от LLM.

    Задачи:
    - Проверить структуру ответа
    - Очистить от лишних пробелов/символов
    - Обработать ошибки парсинга
    """

    def process(self, raw_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Обрабатывает сырой ответ от LLM.

        :param raw_response: Сырой ответ от LLM Client
        :return: Обработанный ответ
        :raises ValueError: Если ответ невалидный
        """
        # Проверяем, что ответ не пустой
        if not raw_response:
            raise ValueError("Пустой ответ от LLM")

        # Проверяем статус
        if raw_response.get("status") == "error":
            # Это fallback или ошибка — возвращаем как есть
            return raw_response

        # Извлекаем текст ответа
        response_text = raw_response.get("response", "")

        # Очистка: убираем лишние пробелы по краям
        cleaned_text = response_text.strip()

        # Проверка: ответ не должен быть пустым после очистки
        if not cleaned_text:
            logger.warning("LLM вернул пустой ответ после очистки")
            return {
                "status": "error",
                "response": "Модель вернула пустой ответ",
                "error": "empty_response",
            }

        # Возвращаем обработанный ответ
        return {
            "status": "success",
            "response": cleaned_text,
            "model": raw_response.get("model", "unknown"),
            "tokens_used": raw_response.get("tokens_used", 0),
        }
