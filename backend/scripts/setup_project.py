from pathlib import Path

import mysql.connector

from core.config import get_settings
from core.logging_config import configure_logging, get_logger
from services.news_service import update_all_news
from services.pattern_service import detect_patterns_for_all_assets
from services.price_service import update_all_prices


configure_logging()
logger = get_logger(__name__)
settings = get_settings()
BASE_DIR = Path(__file__).resolve().parent.parent


def parse_sql_file(path: Path) -> list[str]:
    statements = []
    buffer = []

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("--"):
            continue

        buffer.append(raw_line)
        if line.endswith(";"):
            statements.append("\n".join(buffer).strip().rstrip(";"))
            buffer = []

    if buffer:
        statements.append("\n".join(buffer).strip().rstrip(";"))

    return statements


def run_sql_file(cursor, path: Path) -> None:
    logger.info("Running SQL file: %s", path.name)
    for statement in parse_sql_file(path):
        cursor.execute(statement)


def initialize_database(include_live_updates: bool = False) -> None:
    root_connection = mysql.connector.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        charset=settings.db_charset,
        collation=settings.db_collation,
    )
    root_connection.autocommit = True

    try:
        cursor = root_connection.cursor()
        run_sql_file(cursor, BASE_DIR / "database" / "schema.sql")
        run_sql_file(cursor, BASE_DIR / "database" / "seed_data.sql")
        logger.info("Database schema and seed completed successfully")
    finally:
        root_connection.close()

    if include_live_updates:
        logger.info("Running live update jobs after database initialization")
        prices_saved = update_all_prices()
        news_saved = update_all_news()
        pattern_result = detect_patterns_for_all_assets()
        logger.info(
            "Live jobs completed | prices=%s | news=%s | patterns=%s",
            prices_saved,
            news_saved,
            pattern_result,
        )


if __name__ == "__main__":
    initialize_database(include_live_updates=True)
