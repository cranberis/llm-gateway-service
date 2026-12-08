import time
import logging
from typing import Dict, Any
from llm.prompt_builder import PromptBuilder
from llm.client import LLMClient
from llm.postprocessor import ResponsePostProcessor
from cache.ttl_cache import TTLCache

logger = logging.getLogger(__name__)


class ChatPipeline:
    """
    Бизнес-логика сервиса: связывает все компоненты в единый pipeline.

    Поток данных:
    1. Пользовательский запрос → Prompt Builder
    2. Проверка кеша (если есть — возвращаем сразу)
    3. Сформированный промпт → LLM Client (с retry и fallback)
    4. Пост-обработка ответа (Post-processor)
    5. Сохранение в кеш
    6. Обработанный ответ → Пользователю
    """

    def __init__(self):
        # Инициализируем компоненты pipeline
        self.prompt_builder = PromptBuilder(
            system_prompt="Ты — полезный ассистент. Отвечай кратко и по делу.",
            scenario="general",
        )
        self.llm_client = LLMClient(
            max_retries=3,
            timeout=5.0,
            base_delay=1.0,
            fallback_response="Сервис временно недоступен. Попробуйте позже.",
        )
        self.postprocessor = ResponsePostProcessor()

        # Инициализируем кеш с TTL 10 минут (600 секунд)
        self.cache = TTLCache(ttl_seconds=600)

    def process(self, user_message: str, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Обрабатывает пользовательский запрос через весь pipeline.

        :param user_message: Текст запроса пользователя
        :param temperature: Температура генерации
        :return: Обработанный ответ для пользователя
        """
        pipeline_start = time.time()

        logger.info(
            "Pipeline started",
            extra={
                "event": "pipeline_start",
                "message_length": len(user_message),
                "temperature": temperature,
            },
        )

        # Шаг 1: Формируем промпт
        prompt_start = time.time()
        prompt_data = self.prompt_builder.build(user_message, temperature)
        prompt_latency = (time.time() - prompt_start) * 1000

        logger.info(
            "Prompt built",
            extra={
                "event": "prompt_built",
                "messages_count": len(prompt_data["messages"]),
                "temperature": temperature,
                "latency_ms": round(prompt_latency, 2),
            },
        )

        # Шаг 2: Проверяем кеш
        cache_key = self.cache._build_key(
            message=user_message,
            temperature=temperature,
            system_prompt=self.prompt_builder.system_prompt,
            model=prompt_data.get("model", "unknown"),
        )

        cached_response = self.cache.get(cache_key)
        if cached_response:
            total_latency = (time.time() - pipeline_start) * 1000
            logger.info(
                "Returning cached response",
                extra={
                    "event": "cache_hit",
                    "cache_key": cache_key[:8],
                    "latency_ms": round(total_latency, 2),
                },
            )
            cached_response["cached"] = True
            return cached_response

        # Шаг 3: Кеша нет — вызываем LLM
        llm_start = time.time()
        raw_response = self.llm_client.call_llm(
            prompt=user_message, temperature=temperature
        )
        llm_latency = (time.time() - llm_start) * 1000

        logger.info(
            "LLM response received",
            extra={
                "event": "llm_response",
                "status": raw_response.get("status"),
                "latency_ms": round(llm_latency, 2),
            },
        )

        # Шаг 4: Пост-обработка
        processed_response = self.postprocessor.process(raw_response)

        logger.info(
            "Response processed",
            extra={
                "event": "response_processed",
                "status": processed_response.get("status"),
            },
        )

        # Шаг 5: Сохраняем в кеш (только успехи)
        if processed_response.get("status") == "success":
            self.cache.set(cache_key, processed_response)
            logger.info(
                "Response cached",
                extra={
                    "event": "cache_set",
                    "cache_key": cache_key[:8],
                    "ttl_seconds": self.cache.ttl_seconds,
                },
            )

        # Итоговая метрика
        total_latency = (time.time() - pipeline_start) * 1000
        logger.info(
            "Pipeline completed",
            extra={
                "event": "pipeline_complete",
                "status": processed_response.get("status"),
                "cached": False,
                "total_latency_ms": round(total_latency, 2),
            },
        )

        # Добавляем флаг cached=False
        processed_response["cached"] = False

        return processed_response
