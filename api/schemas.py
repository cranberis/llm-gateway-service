from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Модель запроса к LLM-сервису.

    Валидация:
    - message: обязательное поле, строка от 1 до 1000 символов
    """

    message: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Текст запроса пользователя",
        examples=["Расскажи о погоде в Москве"],
    )


class ChatResponse(BaseModel):
    """
    Модель ответа от LLM-сервиса.
    """

    status: str = Field(..., description="Статус ответа (success/error)")
    response: str = Field(..., description="Ответ от LLM или сообщение об ошибке")
    cached: bool = Field(False, description="Был ли ответ получен из кеша")
