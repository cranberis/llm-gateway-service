import time
import logging
from typing import Dict, Any
from llm.mock import MockLLM

# Настраиваем логгер для этого модуля
logger = logging.getLogger(__name__)


class LLMClient:
    """
    Клиент для вызова LLM с механизмами устойчивости:
    - Timeout (таймаут)
    - Retry с экспоненциальной задержкой (повторные попытки)
    - Fallback (ответ по умолчанию при неудаче)
    """

    def __init__(
        self,
        max_retries: int = 3,
        timeout: float = 5.0,
        base_delay: float = 1.0,
        fallback_response: str = "Сервис временно недоступен. Попробуйте позже.",
    ):
        """
        :param max_retries: Максимальное количество попыток (2-3 по ТЗ)
        :param timeout: Таймаут на одну попытку (секунды)
        :param base_delay: Базовая задержка между попытками (для экспоненциального backoff)
        :param fallback_response: Ответ по умолчанию, если все попытки исчерпаны
        """
        self.max_retries = max_retries
        self.timeout = timeout
        self.base_delay = base_delay
        self.fallback_response = fallback_response

        # В реальном проекте здесь будет инициализация httpx.Client или openai.Client
        # Для учебного примера используем MockLLM
        self.llm = MockLLM(failure_rate=0.3)

    def call_llm(self, prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Вызывает LLM с механизмами устойчивости.

        :param prompt: Текст промпта
        :param temperature: Температура генерации
        :return: Словарь с ответом или fallback
        """
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"LLM call attempt {attempt}/{self.max_retries}")

                # Вызываем LLM (в реальном проекте здесь будет httpx.post(...) с timeout=...)
                response = self.llm.generate(prompt, temperature)

                # Проверяем, не вернул ли LLM невалидный ответ
                if response.get("response") == "INVALID_JSON_RESPONSE":
                    raise ValueError("LLM вернул невалидный JSON")

                logger.info(f"LLM call succeeded on attempt {attempt}")
                return response

            except (TimeoutError, ConnectionError) as e:
                # Эти ошибки временные - делаем retry
                last_error = e
                logger.warning(f"Attempt {attempt} failed: {type(e).__name__}: {e}")

                # Если это последняя попытка - не ждем
                if attempt < self.max_retries:
                    # Экспоненциальная задержка: 1с, 2с, 4с, 8с...
                    delay = self.base_delay * (2 ** (attempt - 1))
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)

            except ValueError as e:
                # Невалидный ответ - не retry, сразу fallback
                logger.error(f"Invalid response from LLM: {e}")
                last_error = e
                break

        # Все попытки исчерпаны - возвращаем fallback
        logger.error(f"All {self.max_retries} attempts failed. Using fallback.")
        return {
            "status": "error",
            "response": self.fallback_response,
            "error": str(last_error) if last_error else "Unknown error",
        }
