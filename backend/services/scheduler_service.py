from apscheduler.schedulers.background import BackgroundScheduler

from core.config import get_settings
from core.logging_config import get_logger
from services.news_service import update_all_news
from services.pattern_service import detect_patterns_for_all_assets
from services.price_service import update_all_prices


logger = get_logger(__name__)
settings = get_settings()
scheduler = None


def _run_job(job_name: str, job_callable):
    try:
        logger.info("Scheduler job started: %s", job_name)
        result = job_callable()
        logger.info("Scheduler job finished: %s | result=%s", job_name, result)
    except Exception as exc:
        logger.exception("Scheduler job failed: %s | error=%s", job_name, exc)


def start_scheduler():
    global scheduler

    if not settings.scheduler_enabled:
        logger.info("Scheduler is disabled by configuration")
        return None

    if scheduler and scheduler.running:
        return scheduler

    scheduler = BackgroundScheduler(timezone=settings.timezone)
    scheduler.add_job(
        lambda: _run_job("market_sync", update_all_prices),
        "interval",
        minutes=settings.scheduler_market_minutes,
        id="market_sync",
        replace_existing=True,
    )
    scheduler.add_job(
        lambda: _run_job("news_sync", update_all_news),
        "interval",
        minutes=settings.scheduler_news_minutes,
        id="news_sync",
        replace_existing=True,
    )
    scheduler.add_job(
        lambda: _run_job("pattern_detection", detect_patterns_for_all_assets),
        "interval",
        minutes=settings.scheduler_patterns_minutes,
        id="pattern_detection",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started successfully")

    if settings.scheduler_run_on_startup:
        _run_job("market_sync_startup", update_all_prices)
        _run_job("news_sync_startup", update_all_news)
        _run_job("pattern_detection_startup", detect_patterns_for_all_assets)

    return scheduler


def stop_scheduler():
    global scheduler

    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped successfully")

    scheduler = None
