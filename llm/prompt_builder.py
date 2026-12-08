from typing import Dict, Any


class PromptBuilder:
    """
    Формирует промпт для LLM из пользовательского запроса и системной инструкции.

    В реальном проекте здесь может быть:
    - Загрузка системного промпта из config/
    - Добавление контекста из базы знаний (RAG)
    - Форматирование в зависимости от сценария (суммаризация, вопрос-ответ, код)
    """

    def __init__(
        self,
        system_prompt: str = "Ты — полезный ассистент. Отвечай кратко и по делу.",
        scenario: str = "general",
    ):
        """
        :param system_prompt: Системная инструкция для LLM
        :param scenario: Сценарий обработки (general, summarization, code_review и т.д.)
        """
        self.system_prompt = system_prompt
        self.scenario = scenario

    def build(self, user_message: str, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Собирает полный промпт для отправки в LLM.

        :param user_message: Текст запроса пользователя
        :param temperature: Температура генерации (0.0 - 1.0)
        :return: Словарь с параметрами для вызова LLM
        """
        # Формируем messages в формате OpenAI API (стандарт индустрии)
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message},
        ]

        return {
            "messages": messages,
            "temperature": temperature,
            "scenario": self.scenario,
            "model": "mock-gpt-4",  # В реальном проекте: "gpt-4", "yandexgpt" и т.д.
        }
