import uvicorn
from fastapi import FastAPI
from api.router import router
from config.logging_config import setup_logging

# Настраиваем JSON-логирование (вызываем ДО создания app)
setup_logging(level="INFO")

# Инициализация приложения FastAPI
app = FastAPI(
    title="LLM Gateway Service",
    description="Минимальный сервис с LLM: pipeline, устойчивость, кеширование.",
    version="1.0.0",
)

# Подключаем роутер из api/router.py
app.include_router(router)


# 2. Базовый эндпоинт для проверки здоровья сервиса (Health Check)
@app.get("/health", tags=["System"])
async def health_check():
    """
    Эндпоинт для проверки того, что сервис запущен и отвечает.
    Используется мониторингом и для ручной проверки.
    """
    return {"status": "ok", "service": "llm_service"}


# 3. Точка входа для запуска сервера
if __name__ == "__main__":
    # reload=True автоматически перезагружает сервер при изменении кода (удобно при разработке)
    # host="0.0.0.0" означает, что сервер будет доступен не только с localhost,
    # но и из локальной сети (потребуется, если будем запускать в Docker в будущем).
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
