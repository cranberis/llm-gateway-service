# LLM Gateway Service

Минимальный сервис-шлюз для работы с LLM (большими языковыми моделями). Демонстрирует архитектуру пользовательского pipeline, механизмы устойчивости (retry, timeout, fallback), кеширование с TTL и структурированное логирование.

> **Примечание:** В учебном проекте используется Mock LLM (заглушка), имитирующая поведение реального LLM API. Для подключения реального провайдера (OpenAI, YandexGPT) достаточно заменить класс `MockLLM` на HTTP-клиент.

## Архитектура проекта

```
Client (Browser)
│
▼
API Layer (FastAPI) ─── Валидация через Pydantic
│
▼
Business Logic (Pipeline) ─── Оркестрация всех компонентов
│
├── 1. Prompt Builder ─── Формирование промпта с системной инструкцией
├── 2. Cache Check ─── Проверка кеша (TTL 10 минут)
│ │
│ ├── HIT ─── Возврат ответа из кеша (~1мс)
│ └── MISS ─── Переход к шагу 3
├── 3. LLM Client ─── Вызов модели с retry/timeout/fallback
│ │
│ ▼
│ Mock LLM / Real Provider (OpenAI, YandexGPT)
│ │
│ ├── Success ─── Переход к шагу 4
│ ├── Timeout/5xx ─── Retry (1с → 2с → 4с)
│ └── All attempts failed ─── Fallback
├── 4. Post-processor ─── Валидация и очистка ответа
└── 5. Cache Save ─── Сохранение успешного ответа в кеш
│
▼
Response to Client (JSON)
```

### Слои приложения

| Слой | Модуль | Ответственность |
|------|--------|-----------------|
| **API** | `api/router.py`, `api/schemas.py` | Приём HTTP-запросов, валидация через Pydantic |
| **Бизнес-логика** | `services/pipeline.py` | Оркестрация pipeline: промпт → кеш → LLM → пост-обработка |
| **LLM** | `llm/client.py`, `llm/mock.py`, `llm/prompt_builder.py`, `llm/postprocessor.py` | Вызов модели с retry/timeout/fallback, формирование промпта, очистка ответа |
| **Кеш** | `cache/ttl_cache.py` | Хранение ответов в памяти с TTL (10 минут) |
| **Конфигурация** | `config/logging_config.py` | JSON-логирование с метриками |

## Возможности

- ✅ **Валидация ввода** — Pydantic проверяет обязательные поля и ограничения (1–1000 символов)
- ✅ **Retry с экспоненциальной задержкой** — до 3 попыток с задержкой 1с → 2с → 4с
- ✅ **Fallback** — понятный ответ пользователю при недоступности LLM
- ✅ **Кеширование с TTL** — повторные запросы возвращаются мгновенно (~1мс вместо ~2000мс)
- ✅ **JSON-логирование** — структурированные логи с метриками latency, cache hit/miss
- ✅ **Разделение ответственности** — каждый модуль отвечает за одну задачу

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone <url-репозитория>
cd llm-gateway-service
```

### 2. Создать виртуальное окружение

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить переменные окружения

```bash
cp .env.example .env
# Отредактировать .env при необходимости
```

### 5. Запустить сервер

```bash
python3 main.py
```

Сервер запустится на `http://0.0.0.0:8000`.

### 6. Открыть Swagger-документацию

Перейти в браузере: **http://127.0.0.1:8000/docs**

## API

### POST /api/v1/chat

Отправить запрос к LLM и получить ответ.

**Request Body:**
```json
{
  "message": "Расскажи о погоде в Москве"
}
```

**Response (успех):**
```json
{
  "status": "success",
  "response": "Mock ответ на: Расскажи о погоде в Москве...",
  "cached": false
}
```

**Response (из кеша):**
```json
{
  "status": "success",
  "response": "Mock ответ на: Расскажи о погоде в Москве...",
  "cached": true
}
```

**Response (fallback):**
```json
{
  "status": "error",
  "response": "Сервис временно недоступен. Попробуйте позже.",
  "cached": false
}
```

**Response (ошибка валидации):**
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "message"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

### GET /health

Проверка работоспособности сервиса.

**Response:**
```json
{
  "status": "ok",
  "service": "llm_gateway"
}
```

## Структура проекта

```
llm-gateway-service/
├── api/                    # API-слой (эндпоинты, схемы)
│   ├── __init__.py
│   ├── router.py           # Роутер FastAPI
│   └── schemas.py          # Pydantic-модели
├── services/               # Бизнес-логика
│   ├── __init__.py
│   └── pipeline.py         # Оркестрация pipeline
├── llm/                    # Работа с LLM
│   ├── __init__.py
│   ├── client.py           # Клиент с retry/timeout/fallback
│   ├── mock.py             # Заглушка LLM для тестирования
│   ├── prompt_builder.py   # Формирование промпта
│   └── postprocessor.py    # Пост-обработка ответа
├── cache/                  # Кеширование
│   ├── __init__.py
│   └── ttl_cache.py        # Кеш с TTL на словаре
├── config/                 # Конфигурация
│   ├── __init__.py
│   └── logging_config.py   # JSON-логирование
├── tests/                  # Тесты (опционально)
│   └── __init__.py
├── main.py                 # Точка входа
├── requirements.txt        # Зависимости
├── .env                    # Переменные окружения (не коммитить!)
├── .env.example            # Пример переменных окружения
├── .gitignore              # Игнорируемые файлы
├── test_report.md          # Отчёт о тестировании
└── README.md               # Этот файл
```

## Тестирование

Подробный отчёт о ручном тестировании см. в файле [test_report.md](./test_report.md).

### Быстрая проверка

1. **Корректный запрос:**
   ```bash
   curl -X POST http://127.0.0.1:8000/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Привет"}'
   ```

2. **Ошибка валидации:**
   ```bash
   curl -X POST http://127.0.0.1:8000/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{"message": ""}'
   ```

3. **Health check:**
   ```bash
   curl http://127.0.0.1:8000/health
   ```

## Зависимости

| Пакет | Версия | Назначение |
|-------|--------|------------|
| fastapi | 0.104.1 | Фреймворк для создания API |
| uvicorn | 0.24.0 | ASGI-сервер |
| pydantic | 2.5.2 | Валидация данных |
| python-dotenv | 1.0.0 | Чтение .env |
| httpx | 0.25.2 | HTTP-клиент (для реального LLM API) |

## Лицензия

MIT

---
