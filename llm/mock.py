import random
import time
from typing import Dict, Any


class MockLLM:
    """
    Заглушка LLM для тестирования без реального API.

    Имитирует поведение внешнего LLM-сервиса:
    - Иногда отвечает успешно
    - Иногда "падает" с таймаутом
    - Иногда возвращает ошибку 500
    - Иногда возвращает невалидный JSON

    В реальном проекте этот класс будет заменен на вызов OpenAI/YandexGPT API.
    """

    def __init__(self, failure_rate: float = 0.3):
        """
        :param failure_rate: Вероятность сбоя (0.0 - 1.0). 0.3 = 30% запросов падают.
        """
        self.failure_rate = failure_rate

    def generate(self, prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Имитирует вызов LLM API.

        :param prompt: Текст промпта
        :param temperature: Температура генерации (0.0 - 1.0)
        :return: Словарь с ответом или исключением
        :raises TimeoutError: Если имитируем таймаут
        :raises ConnectionError: Если имитируем ошибку сети
        :raises ValueError: Если имитируем невалидный ответ
        """
        # Имитируем задержку сети (0.5 - 2 секунды)
        time.sleep(random.uniform(0.5, 2.0))

        # Случайно решаем, упадет ли запрос
        if random.random() < self.failure_rate:
            error_type = random.choice(["timeout", "connection", "invalid"])

            if error_type == "timeout":
                raise TimeoutError("LLM API timeout: ответ не получен за 5 секунд")
            elif error_type == "connection":
                raise ConnectionError("LLM API connection error: сеть недоступна")
            else:
                # Возвращаем невалидный JSON (имитация ошибки парсинга)
                return {"status": "error", "response": "INVALID_JSON_RESPONSE"}

        # Успешный ответ
        return {
            "status": "success",
            "response": f"Mock ответ на: {prompt[:50]}...",
            "model": "mock-gpt-4",
            "tokens_used": random.randint(10, 100),
        }
