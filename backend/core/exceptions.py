from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from core.logging_config import get_logger


logger = get_logger(__name__)


async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.detail,
        },
    )


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "حدث خطأ غير متوقع في الخادم",
        },
    )
