import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _get_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)).strip())
    except (TypeError, ValueError):
        return default


def _get_list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    debug: bool
    host: str
    port: int
    timezone: str
    cors_origins: list[str]

    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    db_charset: str
    db_collation: str
    db_autocommit: bool
    db_pool_size: int

    jwt_secret: str
    jwt_expire_minutes: int

    scheduler_enabled: bool
    scheduler_market_minutes: int
    scheduler_news_minutes: int
    scheduler_patterns_minutes: int
    scheduler_run_on_startup: bool

    log_level: str
    log_file: str

    @property
    def database_config(self) -> dict:
        return {
            "host": self.db_host,
            "port": self.db_port,
            "user": self.db_user,
            "password": self.db_password,
            "database": self.db_name,
            "charset": self.db_charset,
            "collation": self.db_collation,
            "autocommit": self.db_autocommit,
        }


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    _load_env_file(ENV_FILE)

    return Settings(
        app_name=os.getenv("APP_NAME", "FinSight-AI API"),
        app_env=os.getenv("APP_ENV", "development"),
        debug=_get_bool("APP_DEBUG", True),
        host=os.getenv("APP_HOST", "0.0.0.0"),
        port=_get_int("APP_PORT", 8000),
        timezone=os.getenv("APP_TIMEZONE", "Africa/Cairo"),
        cors_origins=_get_list("APP_CORS_ORIGINS", ["http://localhost:3000", "http://127.0.0.1:3000"]),
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=_get_int("DB_PORT", 3306),
        db_user=os.getenv("DB_USER", "root"),
        db_password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "finsight_ai_db"),
        db_charset=os.getenv("DB_CHARSET", "utf8mb4"),
        db_collation=os.getenv("DB_COLLATION", "utf8mb4_unicode_ci"),
        db_autocommit=_get_bool("DB_AUTOCOMMIT", False),
        db_pool_size=_get_int("DB_POOL_SIZE", 5),
        jwt_secret=os.getenv("JWT_SECRET", "change-me-in-production"),
        jwt_expire_minutes=_get_int("JWT_EXPIRE_MINUTES", 120),
        scheduler_enabled=_get_bool("SCHEDULER_ENABLED", True),
        scheduler_market_minutes=_get_int("SCHEDULER_MARKET_MINUTES", 60),
        scheduler_news_minutes=_get_int("SCHEDULER_NEWS_MINUTES", 180),
        scheduler_patterns_minutes=_get_int("SCHEDULER_PATTERNS_MINUTES", 120),
        scheduler_run_on_startup=_get_bool("SCHEDULER_RUN_ON_STARTUP", False),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        log_file=os.getenv("LOG_FILE", "logs/finsight.log"),
    )
