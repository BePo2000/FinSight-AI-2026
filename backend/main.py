import time
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from core.config import get_settings
from core.exceptions import http_exception_handler, unhandled_exception_handler
from core.logging_config import configure_logging, get_logger
from database import test_connection
from routers import ai_router, assets, market, news, users
from services.scheduler_service import start_scheduler, stop_scheduler


configure_logging()
logger = get_logger(__name__)
settings = get_settings()
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
FRONTEND_STATIC_DIR = FRONTEND_DIR / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s in %s mode", settings.app_name, settings.app_env)
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()
        logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description="""
    ## 🇪🇬 منصة FinSight-AI لتحليل السوق المصري

    منصة ذكية لتحليل وتتبع تقلبات أسعار الذهب والعملات والأسهم المصرية والمعادن
    مع أخبار اقتصادية وتحليلات ذكاء اصطناعي وأنماط سعرية.
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_STATIC_DIR), name="static")


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    started_at = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - started_at) * 1000
    logger.info("%s %s -> %s (%.2f ms)", request.method, request.url.path, response.status_code, duration_ms)
    return response


app.include_router(assets.router)
app.include_router(market.router)
app.include_router(news.router)
app.include_router(ai_router.router)
app.include_router(users.router)


@app.get("/", include_in_schema=False)
def frontend_home():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)

    return {
        "status": "error",
        "message": "Frontend files are missing",
    }


@app.get("/api", tags=["الرئيسية"])
def root():
    return {
        "name": settings.app_name,
        "description": "منصة تحليل وتتبع تقلبات السوق المصري بالذكاء الاصطناعي",
        "version": "2.0.0",
        "environment": settings.app_env,
        "features": [
            "أسعار الذهب بكل العيارات",
            "أسعار العملات مقابل الجنيه",
            "20 سهمًا من السوق المصري",
            "6 معادن عالمية",
            "تحليل أخبار اقتصادية",
            "أنماط مكتشفة بالذكاء الاصطناعي",
            "قائمة متابعة وتنبيهات للمستخدم",
        ],
        "endpoints": {
            "docs": "/docs",
            "frontend": "/",
            "assets": "/api/assets",
            "market": "/api/market/latest",
            "news": "/api/news",
            "ai_patterns": "/api/ai/patterns",
            "auth": "/api/users/login",
        },
    }


@app.post("/api/ai-insights", tags=["الذكاء الاصطناعي - AI Patterns"])
async def ai_insights_mock(request: Request):
    """
    Mock endpoint to handle requests from AIInsights.tsx and prevent 404 errors.
    """
    try:
        body = await request.json()
        language = body.get("language", "en")
    except Exception:
        language = "en"
        
    if language == "ar":
        analysis = "## 📊 تحليل الذكاء الاصطناعي المبدئي\n\nبناءً على البيانات اللحظية الحالية للسوق، نلاحظ استقراراً في مستويات المقاومة الرئيسية للذهب، بينما يظهر سهم CIB زخماً إيجابياً طفيفاً.\n\n*ملاحظة: هذا تحليل تجريبي سريع (Mock).*."
    else:
        analysis = "## 📊 Preliminary AI Analysis\n\nBased on current live market data, we observe stability in major resistance levels for Gold, while CIB stock shows slight positive momentum.\n\n*Note: This is a fast mock analysis.*"
        
    return {
        "status": "success",
        "analysis": analysis
    }


@app.get("/health", tags=["الرئيسية"])
def health_check():
    db_status = test_connection()
    return {
        "status": "success",
        "app": settings.app_name,
        "database": db_status,
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=settings.debug)
