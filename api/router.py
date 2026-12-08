from fastapi import APIRouter, HTTPException
from api.schemas import ChatRequest, ChatResponse
from services.pipeline import ChatPipeline

router = APIRouter(prefix="/api/v1", tags=["Chat"])

# Создаем экземпляр pipeline (в реальном проекте — dependency injection)
pipeline = ChatPipeline()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Отправить запрос к LLM и получить ответ.

    Pipeline:
    1. Валидация входных данных (Pydantic)
    2. Формирование промпта (Prompt Builder)
    3. Проверка кеша (если есть — возвращаем сразу)
    4. Вызов LLM с retry и fallback (LLM Client)
    5. Пост-обработка ответа (Post-processor)
    6. Сохранение в кеш (если успех)

    - **message**: текст запроса (1-1000 символов)

    Возвращает ответ от LLM, fallback при сбое, или ответ из кеша.
    """
    try:
        # Запускаем pipeline
        result = pipeline.process(user_message=request.message, temperature=0.7)

        # Определяем статус ответа
        status = "success" if result.get("status") == "success" else "error"

        return ChatResponse(
            status=status,
            response=result.get("response", "Unknown error"),
            cached=result.get("cached", False),  # ← ИСПРАВЛЕНО: берём из результата
        )

    except Exception as e:
        logger = __import__("logging").getLogger(__name__)
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
