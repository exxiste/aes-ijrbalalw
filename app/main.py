import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import auth, chat

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("chatbot_app")

app = FastAPI(
    title="Чат-бот поддержки API",
    description="Итоговый проект по курсу «Разработка программных модулей. Продвинутый Python»",
    version="1.0.0",
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
        duration = round(time.time() - start_time, 4)
        logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({duration}s)")
        return response
    except Exception as exc:
        logger.error(f"Ошибка при обработке {request.method} {request.url.path}: {exc}", exc_info=True)
        return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})

app.include_router(auth.router)
app.include_router(chat.router)
